import json
import logging
import os
import re
import time
import warnings
from pathlib import Path
from typing import Optional, Tuple

from dotenv import load_dotenv

with warnings.catch_warnings():
    warnings.simplefilter("ignore", FutureWarning)
    import google.generativeai as genai
from google.generativeai.types import generation_types

_BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(_BACKEND_DIR / ".env")

logger = logging.getLogger(__name__)

# 1.5 首選；2.5 已移除；2.0 仍可能因地區／專案受限，故放後備。
MODEL_CANDIDATES = (
    "gemini-3.1-flash-lite",
    "gemini-3-flash-preview",
    "gemini-flash-latest",
)

# Exponential backoff：僅針對可恢復的限流（429）；401／404 等不重試、不 backoff。
BACKOFF_BASE_SECONDS = 1.0
BACKOFF_MULTIPLIER = 2.0
BACKOFF_MAX_SECONDS = 32.0
BACKOFF_MAX_ATTEMPTS = 5
MAX_OUTPUT_TOKENS_JSON = int(os.getenv("GEMINI_MAX_OUTPUT_TOKENS", "1024"))


ALLOWED_CATEGORIES = (
    "感情",
    "人際",
    "學業/工作",
    "財務",
    "健康",
    "人生方向",
)

# JSON 結構化輸出：較低 temperature 較穩定（建議 0.1～0.3）；可用 GEMINI_JSON_TEMPERATURE 覆寫
TEMPERATURE_JSON = float(os.getenv("GEMINI_JSON_TEMPERATURE", "0.2"))


def _response_schema_dict() -> dict:
    """OpenAPI-style schema；SDK 接受 dict。"""
    return {
        "type": "object",
        "properties": {
            "category": {"type": "string", "enum": list(ALLOWED_CATEGORIES)},
            "explanation": {"type": "string"},
        },
        "required": ["category", "explanation"],
    }


DEFAULT_CATEGORY = "人生方向"
DEFAULT_EXPLANATION = "目前無法取得 AI 解釋，先相信你的直覺，並從眼前最可行的一小步開始。"
QUOTA_EXPLANATION = (
    "（Gemini API 配額已滿或免費額度為 0）請至 Google AI Studio 檢查計費與用量限制，"
    "調整配額後再試。"
)
MODEL_UNAVAILABLE_EXPLANATION = (
    "（Gemini 模型無法使用：API 回傳 404 或該模型已停用／不開放給新專案）"
    "請更新後端程式中的模型清單，或至 Google AI Studio 確認目前可用的模型名稱。"
)
JSON_PARSE_EXPLANATION = (
    "（AI 已回應但格式無法解析為 JSON）請稍後再試；若持續發生，請檢查後端選用的 Gemini 模型與提示詞。"
)
INVALID_API_KEY_EXPLANATION = (
    "（Gemini API 金鑰無效或未授權，HTTP 401）請檢查 backend/.env 的 GEMINI_API_KEY 是否正確。"
)
SAFETY_FILTER_EXPLANATION = (
    "（內容觸發 Gemini 安全或引用限制）請調整問題或換個說法後再試。"
)


def _persist_last_gemini_raw(model_name: str, json_mode: bool, raw: str) -> None:
    """Write latest model output text to backend/gemini_last_raw.txt for inspection."""
    flag = os.getenv("GEMINI_SAVE_LAST_RAW", "1").strip().lower()
    if flag in ("0", "false", "no", "off"):
        return
    path = _BACKEND_DIR / "gemini_last_raw.txt"
    try:
        from datetime import datetime, timezone

        header = (
            f"saved_at_utc={datetime.now(timezone.utc).isoformat()}\n"
            f"model={model_name}\n"
            f"json_mode={json_mode}\n"
            f"chars={len(raw)}\n"
            "---\n"
        )
        path.write_text(header + raw, encoding="utf-8")
        # region agent log
        _agent_debug_log(
            "persist_last_raw",
            "H_parse",
            {
                "model": model_name,
                "json_mode": bool(json_mode),
                "chars": len(raw),
                "preview": raw[:120],
            },
        )
        # endregion
    except Exception:
        pass


def _resource_exhausted_has_retry_hint(exc: BaseException) -> bool:
    """Google 常在可恢復限流時附上 Please retry in …。"""
    text = str(exc).lower()
    return (
        "please retry" in text
        or "retry in" in text
        or "retry_delay" in text
        or ("retry" in text and "second" in text)
    )


def _is_permanent_quota_block(exc: BaseException) -> bool:
    """配額用盡或無恢復窗口：不應對同一請求做 exponential backoff。"""
    text = str(exc).lower()
    if "limit: 0" in text:
        return True
    try:
        from google.api_core.exceptions import ResourceExhausted

        if isinstance(exc, ResourceExhausted):
            # 可恢復的 burst 通常會帶 retry 提示；否則視為配額／硬限制
            if not _resource_exhausted_has_retry_hint(exc):
                return True
    except Exception:
        pass
    return False


def _should_exponential_backoff(exc: BaseException) -> bool:
    """僅在「可能因等待而恢復」的限流上 backoff。"""
    if _is_permanent_quota_block(exc):
        return False
    if _should_abort_no_backoff(exc):
        return False
    try:
        from google.api_core.exceptions import ResourceExhausted

        if isinstance(exc, ResourceExhausted):
            return _resource_exhausted_has_retry_hint(exc)
    except Exception:
        pass
    text = str(exc).lower()
    return "429" in text or "resource exhausted" in text


def _should_abort_no_backoff(exc: BaseException) -> bool:
    """401 / invalid key / 404 model / 安全攔截：不重試、不 backoff（由外層決定是否換模型或整段中斷）。"""
    if isinstance(exc, ValueError):
        msg = str(exc).lower()
        if "blocked by gemini safety" in msg or "recitation filters" in msg:
            return True
    try:
        from google.api_core import exceptions as gexc

        if isinstance(exc, (gexc.Unauthenticated, gexc.Unauthorized, gexc.NotFound)):
            return True
    except Exception:
        pass
    text = str(exc).lower()
    if "401" in text or "invalid api key" in text or "api key not valid" in text:
        return True
    if "404" in text and ("model" in text or "not found" in text or "not available" in text):
        return True
    return False


def _is_invalid_api_key_error(exc: Optional[BaseException]) -> bool:
    if exc is None:
        return False
    try:
        from google.api_core import exceptions as gexc

        if isinstance(exc, (gexc.Unauthenticated, gexc.Unauthorized)):
            return True
    except Exception:
        pass
    text = str(exc).lower()
    return (
        "401" in text
        or "invalid api key" in text
        or "api key not valid" in text
        or "request had invalid authentication credentials" in text
    )


def _is_quota_error(exc: Optional[BaseException]) -> bool:
    if exc is None:
        return False
    try:
        from google.api_core.exceptions import ResourceExhausted

        if isinstance(exc, ResourceExhausted):
            return True
    except Exception:
        pass
    text = str(exc).lower()
    return (
        "429" in text
        or "resource exhausted" in text
        or ("quota" in text and "exceed" in text)
        or "limit: 0" in text
    )


def _is_model_unavailable_error(exc: Optional[BaseException]) -> bool:
    """404 / model deprecated / not found for generateContent."""
    if exc is None:
        return False
    if _is_invalid_api_key_error(exc):
        return False
    try:
        from google.api_core.exceptions import NotFound

        if isinstance(exc, NotFound):
            return True
    except Exception:
        pass
    text = str(exc).lower()
    return (
        "404" in text
        and ("model" in text or "not found" in text or "no longer available" in text)
    )


def _is_json_parse_error(exc: Optional[BaseException]) -> bool:
    if exc is None:
        return False
    if _is_safety_filter_error(exc):
        return False
    return isinstance(exc, ValueError) and "json" in str(exc).lower()


def _is_safety_filter_error(exc: Optional[BaseException]) -> bool:
    if exc is None or not isinstance(exc, ValueError):
        return False
    msg = str(exc).lower()
    return "blocked by gemini safety" in msg or "recitation filters" in msg


def _finish_reason_int(fr) -> int:
    if fr is None:
        return 0
    if isinstance(fr, int):
        return fr
    val = getattr(fr, "value", None)
    if isinstance(val, int):
        return val
    try:
        return int(fr)
    except (TypeError, ValueError):
        return 0


# protos Candidate.FinishReason：STOP=1, MAX_TOKENS=2, SAFETY=3, RECITATION=4, OTHER=5
_FINISH_REASON_STOP = 1
_FINISH_REASON_SAFETY = 3
_FINISH_REASON_MAX_TOKENS = 2
_FINISH_REASON_RECITATION = 4


def _check_response_candidates(response, model_name: str) -> None:
    """記錄 finish_reason；安全／引用封鎖時立即失敗（不做 backoff）。"""
    if not response.candidates:
        logger.warning("Gemini: no candidates (model=%s)", model_name)
        raise ValueError("No candidates in Gemini response")
    cand = response.candidates[0]
    fr_raw = cand.finish_reason
    fr = _finish_reason_int(fr_raw)
    # region agent log
    _agent_debug_log(
        "candidate_finish_reason",
        "H_parse",
        {"model": model_name, "finish_reason_int": fr, "finish_reason_raw": str(fr_raw)},
    )
    # endregion
    if fr == _FINISH_REASON_SAFETY:
        logger.warning(
            "Gemini: blocked by safety filters (finish_reason=%s, model=%s)",
            fr_raw,
            model_name,
        )
        raise ValueError("Blocked by Gemini safety filters")
    if fr == _FINISH_REASON_RECITATION:
        logger.warning(
            "Gemini: blocked by recitation (finish_reason=%s, model=%s)",
            fr_raw,
            model_name,
        )
        raise ValueError("Blocked by Gemini recitation filters")
    if fr == _FINISH_REASON_MAX_TOKENS:
        logger.warning(
            "Gemini: truncated by max tokens (finish_reason=%s, model=%s)",
            fr_raw,
            model_name,
        )
        raise ValueError("Gemini output truncated by max tokens")
    if fr not in (0, _FINISH_REASON_STOP):
        logger.warning(
            "Gemini: non-STOP finish_reason int=%s raw=%s (model=%s)",
            fr,
            fr_raw,
            model_name,
        )


# region agent log
def _debug_log_path() -> Path:
    # backend/ai/gemini_client.py -> repo root
    return Path(__file__).resolve().parent.parent.parent / ".cursor" / "debug-772e5e.log"


def _agent_debug_log(message: str, hypothesis_id: str, data: dict) -> None:
    import time

    entry = {
        "sessionId": "772e5e",
        "timestamp": int(time.time() * 1000),
        "location": "gemini_client.py",
        "message": message,
        "hypothesisId": hypothesis_id,
        "data": data,
    }
    try:
        log_path = _debug_log_path()
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(log_path, "a", encoding="utf-8") as _df:
            _df.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        pass


# endregion


def _extract_json_block(text: str) -> dict:
    """
    在 response_mime_type + response_schema 生效時，本體應為單一 JSON 物件。
    仍保留輕量後備：若出現 ```json 柵欄或前後雜訊，代表 schema 可能未生效（SDK／模型），便於除錯。
    """
    text = (text or "").strip()
    if not text:
        raise ValueError("Empty Gemini response")

    try:
        parsed = json.loads(text)
        # region agent log
        _agent_debug_log(
            "extract_json_direct_ok",
            "H_parse",
            {"chars": len(text)},
        )
        # endregion
        return parsed
    except json.JSONDecodeError as e:
        # region agent log
        _agent_debug_log(
            "extract_json_direct_fail",
            "H_parse",
            {"chars": len(text), "err": str(e)[:120], "preview": text[:120]},
        )
        # endregion

    fence = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if fence:
        inner = fence.group(1).strip()
        try:
            parsed = json.loads(inner)
            # region agent log
            _agent_debug_log(
                "extract_json_fence_ok",
                "H_parse",
                {"chars": len(inner)},
            )
            # endregion
            return parsed
        except json.JSONDecodeError as e:
            # region agent log
            _agent_debug_log(
                "extract_json_fence_fail",
                "H_parse",
                {"chars": len(inner), "err": str(e)[:120], "preview": inner[:120]},
            )
            # endregion
            text = inner
    else:
        logger.debug(
            "Gemini JSON fallback: direct json.loads failed; trying brace slice / fence path"
        )

    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or start >= end:
        # region agent log
        _agent_debug_log(
            "extract_json_brace_missing",
            "H_parse",
            {"start": start, "end": end, "chars": len(text), "preview": text[:120]},
        )
        # endregion
        raise ValueError("Gemini response is not valid JSON")

    sliced = text[start : end + 1]
    try:
        parsed = json.loads(sliced)
        # region agent log
        _agent_debug_log(
            "extract_json_brace_ok",
            "H_parse",
            {"chars": len(sliced), "start": start, "end": end},
        )
        # endregion
        return parsed
    except json.JSONDecodeError as e:
        # region agent log
        _agent_debug_log(
            "extract_json_brace_fail",
            "H_parse",
            {"chars": len(sliced), "err": str(e)[:120], "preview": sliced[:120]},
        )
        # endregion
        raise


def _normalize_category(raw_category: str) -> str:
    category = (raw_category or "").strip()
    if category in ALLOWED_CATEGORIES:
        return category
    return DEFAULT_CATEGORY


def _response_text(response) -> str:
    try:
        text = response.text
        return (text or "").strip()
    except Exception:
        return ""


def _generate_raw_text(model_name: str, prompt: str) -> str:
    """僅使用 JSON 模式 + response_schema；429 時對同一模型 exponential backoff。"""
    generation_config = generation_types.GenerationConfig(
        temperature=TEMPERATURE_JSON,
        max_output_tokens=MAX_OUTPUT_TOKENS_JSON,
        response_mime_type="application/json",
        response_schema=_response_schema_dict(),
    )

    delay = BACKOFF_BASE_SECONDS
    last_exc: Optional[BaseException] = None

    for attempt in range(BACKOFF_MAX_ATTEMPTS):
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt, generation_config=generation_config)
            _check_response_candidates(response, model_name)
            raw = _response_text(response)
            if not raw:
                fr = (
                    _finish_reason_int(response.candidates[0].finish_reason)
                    if response.candidates
                    else None
                )
                logger.warning(
                    "Gemini: empty text after generate_content (finish_reason_int=%s, model=%s)",
                    fr,
                    model_name,
                )
                raise ValueError("Empty Gemini response text")
            _persist_last_gemini_raw(model_name, True, raw)
            return raw
        except Exception as exc:
            last_exc = exc
            # region agent log
            _agent_debug_log(
                "model_attempt_exception",
                "H_parse",
                {
                    "model": model_name,
                    "attempt": attempt + 1,
                    "err_type": type(exc).__name__,
                    "err_msg": str(exc)[:160],
                },
            )
            # endregion
            if _should_abort_no_backoff(exc):
                raise exc
            will_retry = (
                attempt < BACKOFF_MAX_ATTEMPTS - 1 and _should_exponential_backoff(exc)
            )
            if will_retry:
                sleep_s = min(delay, BACKOFF_MAX_SECONDS)
                logger.info(
                    "Gemini rate limit; exponential backoff %.1fs (attempt %s/%s, model=%s)",
                    sleep_s,
                    attempt + 1,
                    BACKOFF_MAX_ATTEMPTS,
                    model_name,
                )
                time.sleep(sleep_s)
                delay = min(delay * BACKOFF_MULTIPLIER, BACKOFF_MAX_SECONDS)
                continue
            raise exc

    raise last_exc if last_exc else RuntimeError("Gemini request failed with no exception captured")


def generate_category_and_explanation(question: str, answer: str) -> Tuple[str, str]:
    """Generate category/explanation via Gemini, fallback on error."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip().strip('"').strip("'")
    # region agent log
    _agent_debug_log(
        "gemini_env_check",
        "H1",
        {"has_key": bool(api_key), "key_len": len(api_key)},
    )
    # endregion
    if not api_key:
        # region agent log
        _agent_debug_log("gemini_no_api_key", "H1", {})
        # endregion
        return DEFAULT_CATEGORY, DEFAULT_EXPLANATION

    genai.configure(api_key=api_key)
    prompt = f"""
你是「答案之書」的分析助手。
請根據使用者問題與抽到的答案，給出精準分類與簡短可執行解釋。
解釋 60～100 字，語氣溫和，不提及自己是 AI。

使用者問題：{question}
抽到的答案：{answer}
""".strip()

    last_error: Optional[Exception] = None
    for model_name in MODEL_CANDIDATES:
        try:
            raw = _generate_raw_text(model_name, prompt)
            parsed = _extract_json_block(raw)
            category = _normalize_category(str(parsed.get("category", "")))
            explanation = str(parsed.get("explanation", "")).strip() or DEFAULT_EXPLANATION
            # region agent log
            _agent_debug_log(
                "gemini_success",
                "H3",
                {
                    "model": model_name,
                    "json_mode": True,
                    "expl_len": len(explanation),
                    "is_default_expl_text": explanation == DEFAULT_EXPLANATION,
                    "category": category,
                },
            )
            # endregion
            return category, explanation
        except Exception as exc:
            last_error = exc
            # region agent log
            _agent_debug_log(
                "model_final_exception",
                "H_parse",
                {"model": model_name, "err_type": type(exc).__name__, "err_msg": str(exc)[:180]},
            )
            # endregion
            if _is_invalid_api_key_error(exc) or _is_safety_filter_error(exc):
                break
            continue

    if last_error:
        logger.warning("Gemini generation failed after model fallbacks: %s", last_error)
    quota_hit = _is_quota_error(last_error)
    # region agent log
    _agent_debug_log(
        "gemini_fallback_final",
        "H2",
        {
            "last_err_type": type(last_error).__name__ if last_error else None,
            "last_err_msg": (str(last_error)[:400] if last_error else None),
            "quota_detected": quota_hit,
        },
    )
    # endregion
    if quota_hit:
        return DEFAULT_CATEGORY, QUOTA_EXPLANATION
    if _is_invalid_api_key_error(last_error):
        return DEFAULT_CATEGORY, INVALID_API_KEY_EXPLANATION
    if _is_safety_filter_error(last_error):
        return DEFAULT_CATEGORY, SAFETY_FILTER_EXPLANATION
    if _is_model_unavailable_error(last_error):
        return DEFAULT_CATEGORY, MODEL_UNAVAILABLE_EXPLANATION
    if _is_json_parse_error(last_error):
        return DEFAULT_CATEGORY, JSON_PARSE_EXPLANATION
    return DEFAULT_CATEGORY, DEFAULT_EXPLANATION
