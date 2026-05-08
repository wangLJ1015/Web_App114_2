# Web_App114_2

答案之書（The Book of Answer）專案，前端使用 Vue + Vite，後端使用 Flask + SQLite。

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

### 1) 啟動 Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 init_db.py
python3 seed_answer_db.py
python3 app.py
```

預設 API 位址：`http://127.0.0.1:5001`

### 2) 啟動 Frontend

```bash
cd frontend/AnswerBook
npm install
npm run dev
```

預設前端位址：`http://localhost:5173`（若被占用會自動換 port）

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
