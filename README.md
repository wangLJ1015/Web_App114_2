# Web_App114_2

答案之書（The Book of Answer）專案，前端使用 Vue + Vite，後端使用 Flask + SQLite。

AI 設定與引導文件：`docs/AI_SETUP_GUIDE.md`

## 專案架構圖

```mermaid
flowchart LR
    U[User Browser] --> F[Frontend<br/>Vue 3 + Vite]
    F -->|POST /api/answer| B[Backend<br/>Flask app.py]
    F -->|GET /api/hot-topics| B
    F -->|GET /api/history| B
    B --> D[(SQLite<br/>backend/database.sqlite)]
```

## 目錄結構

```text
Web_App114_2/
├── frontend/
│   └── AnswerBook/          # Vue 專案
├── backend/                 # Flask API + SQLite scripts
├── database/                # 文件/備註
└── docs/                    # 文件
```

## 快速開始

### 0) 先進入專案根目錄

```bash
cd /Users/times1/Documents/NTU/IM/2-2/WAP/final_project/Web_App114_2
```

### 1) 設定 Gemini API 金鑰（Backend）

在 `backend/` 目錄建立 `.env`：

```bash
cd /Users/times1/Documents/NTU/IM/2-2/WAP/final_project/Web_App114_2/backend
cat > .env <<'EOF'
GEMINI_API_KEY=your_gemini_api_key_here
EOF
```

說明：
- 若未設定 `GEMINI_API_KEY`，系統會自動使用 fallback 解釋與預設分類 `人生方向`，不會中斷 API。
- 問題分類固定為 6 類：`感情`、`人際`、`學業/工作`、`財務`、`健康`、`人生方向`。
- 修改 `.env` 後請**重啟** `python3 app.py`，否則後端仍可能讀不到新的 `GEMINI_API_KEY`。
- 後端會固定從 **`backend/.env`** 載入金鑰（與你從哪個資料夾啟動 Flask 無關）。
- 若你剛 `git pull` 後更新了後端相依套件，請在 `backend/` 重新執行一次 `pip install -r requirements.txt`，並重啟 `python3 app.py`。

### 2) 啟動 Backend（開一個終端機）

```bash
cd /Users/times1/Documents/NTU/IM/2-2/WAP/final_project/Web_App114_2/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 init_db.py
python3 seed_answer_db.py
python3 app.py
```

預設 API 位址：`http://127.0.0.1:5001`

### 3) 啟動 Frontend（另一個終端機）

```bash
cd /Users/times1/Documents/NTU/IM/2-2/WAP/final_project/Web_App114_2/frontend/AnswerBook
npm install
npm run dev
```

預設前端位址：`http://localhost:5173`（若被占用會自動換 port）

### 4) 快速測試 AI 回傳

```bash
curl -X POST http://127.0.0.1:5001/api/answer \
  -H "Content-Type: application/json" \
  -d '{"question":"我最近對未來很焦慮，該怎麼做？"}'
```

預期 JSON 會包含：
- `answer`
- `explanation`（由 Gemini 生成，或 fallback）
- `category`（固定 6 類之一）
- `question`

### 5) 常見啟動錯誤排查

- **AI 解釋一直顯示「目前無法取得 AI 解釋」**
  - 確認 `backend/.env` 有 `GEMINI_API_KEY=` 且已重啟後端。
  - Google Gemini **免費額度用完或觸發配額（429）** 時也會退回這段提示；請到 [Google AI Studio](https://aistudio.google.com/) 查看用量／稍後再試，或依官方說明開啟計費／提高配額。
- `Could not open requirements file: requirements.txt`
  - 代表你不在 `backend/` 目錄，請先 `cd .../backend` 再執行 `pip install -r requirements.txt`
- `Could not read package.json` 或 `ENOENT .../Web_App114_2/package.json`
  - 代表你不在 `frontend/AnswerBook/` 目錄，請先 `cd .../frontend/AnswerBook` 再執行 `npm install` / `npm run dev`
- 若 port 衝突
  - Backend 可先確認 `5001` 是否被占用；Frontend (Vite) 會自動改用其他可用 port

## 前後端串接重點

- 前端呼叫：`frontend/AnswerBook/src/services/api.js`
- 後端 API：`backend/app.py` 的 `POST /api/answer`、`GET /api/hot-topics`、`GET /api/history`
- 前端目前預期回傳欄位：
  - `answer`
  - `explanation`
  - `category`
  - `question`
- Home 頁資料來源：
  - `熱門詢問`：後端 `GET /api/hot-topics`（分類熱度）
  - `歷史紀錄`：後端 `GET /api/history`（全站最新提問）
