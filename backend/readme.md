# Backend README

本目錄是答案之書的後端服務，技術為 `Flask + SQLite`。

## 目錄結構

```text
backend/
├── app.py              # Flask API 入口
├── requirements.txt
├── ai/                 # Gemini 分類與解釋
├── scripts/            # 資料庫初始化與種子資料
│   ├── init_db.py
│   └── seed_answer_db.py
├── tests/
└── database.sqlite     # 執行期產生（gitignore）
```

## 後端架構圖

```mermaid
flowchart TD
    A[Client / Frontend] -->|POST /api/answer| B[Flask app.py]
    A -->|GET /api/hot-topics| B
    A -->|GET /api/history| B
    B --> C[get_db_connection]
    C --> D[(database.sqlite)]

    D --> Q[questions]
    D --> ANS[answers]
    D --> H[history]
    D --> CS[category_stats]

    B --> AI[ai/gemini_client.py]
    B --> R[API JSON Response]
```

## 主要檔案

- `app.py`: API 入口，包含 `POST /api/answer`
- `scripts/init_db.py`: 初始化 SQLite 資料表
- `scripts/seed_answer_db.py`: 填入測試用答案資料
- `ai/gemini_client.py`: Gemini 分類與 AI 解釋
- `requirements.txt`: Python 相依套件

## 啟動方式

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/init_db.py
python3 scripts/seed_answer_db.py
python3 app.py
```

啟動後預設監聽：`http://127.0.0.1:5001`

## API 規格

問題分類固定為 6 類：`感情`、`人際`、`學業/工作`、`財務`、`健康`、`人生方向`。

### POST `/api/answer`

Request body:

```json
{
  "question": "我今天適合開始新計畫嗎？"
}
```

Success response (`200`):

```json
{
  "success": true,
  "message": "ok",
  "question": "我今天適合開始新計畫嗎？",
  "answer": "放手去做吧！",
  "explanation": "（Gemini 生成的解釋，或 fallback 預設句）...",
  "category": "人生方向",
  "question_id": 1,
  "answer_id": 3,
  "data": {
    "question": "我今天適合開始新計畫嗎？",
    "answer": "放手去做吧！",
    "explanation": "（Gemini 生成的解釋，或 fallback 預設句）...",
    "category": "人生方向",
    "question_id": 1,
    "answer_id": 3,
    "ai_explanation": "（Gemini 生成的解釋，或 fallback 預設句）..."
  }
}
```

Error response:

- `400`: `question` 空白
- `500`: 資料庫無答案或伺服器錯誤

### GET `/api/hot-topics?limit=5`

Success response (`200`):

```json
{
  "success": true,
  "message": "ok",
  "data": [
    {
      "category": "人生方向",
      "count": 14
    },
    {
      "category": "學業/工作",
      "count": 7
    }
  ]
}
```

### GET `/api/history?limit=10`

Success response (`200`):

```json
{
  "success": true,
  "message": "ok",
  "data": [
    {
      "history_id": 12,
      "question": "我該轉換跑道嗎？",
      "category": "學業/工作",
      "answer": "先讓自己冷靜一天再決定。",
      "explanation": "（Gemini 生成的解釋，或 fallback 預設句）...",
      "created_at": "2026-05-08 08:30:10"
    }
  ]
}
```

## 快速測試

```bash
curl -X POST http://127.0.0.1:5001/api/answer \
  -H "Content-Type: application/json" \
  -d '{"question":"測試"}'

curl "http://127.0.0.1:5001/api/hot-topics?limit=5"

curl "http://127.0.0.1:5001/api/history?limit=10"
```
