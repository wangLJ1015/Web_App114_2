# AI 使用說明（非工程背景版本）

這份文件是給一般使用者看的，只要照步驟做，不需要懂程式。

---

## 1) 第一次使用：設定金鑰

1. 打開檔案 `backend/.env`
2. 找到這一行：

```env
GEMINI_API_KEY=
```

3. 把你的 Gemini 金鑰貼在 `=` 後面，例如：

```env
GEMINI_API_KEY=你的金鑰內容
```

4. 存檔

---

## 2) 設定後一定要重啟

只要你改過 `backend/.env`，就一定要重啟後端，不然系統不會讀到新設定。

---

## 3) 如何啟動系統

### 後端（Backend）

```bash
cd /Users/times1/Documents/NTU/IM/2-2/WAP/final_project/Web_App114_2/backend
source .venv/bin/activate
python3 app.py
```

看到 `Running on http://127.0.0.1:5001` 代表成功。

### 前端（Frontend）

```bash
cd /Users/times1/Documents/NTU/IM/2-2/WAP/final_project/Web_App114_2/frontend/AnswerBook
npm run dev
```

看到 `Local: http://localhost:5173/` 代表成功。

---

## 4) 功能是否正常（快速檢查）

開啟網頁後問一題，若有看到：
- `answer`
- `explanation`
- `category`

代表功能正常。

---

## 5) 常見問題（照這個順序檢查）

### 問題 A：一直顯示「目前無法取得 AI 解釋」

請依序檢查：
1. `backend/.env` 是否真的有填 `GEMINI_API_KEY`
2. 填完後是否有重啟後端
3. 後端終端有沒有錯誤訊息（401 / 404 / 429）

---

### 問題 B：後端出現 `401`（金鑰錯誤）

- 代表金鑰無效或貼錯
- 請重新複製一組 Gemini 金鑰，更新到 `backend/.env`
- 重啟後端再試一次

---

### 問題 C：後端出現 `404 model not found`

- 代表某個模型目前不可用
- 這通常是服務端可用模型變更，不是你操作錯誤
- 請把錯誤訊息提供給維護者協助調整

---

### 問題 D：後端出現 `429 quota exceeded`

- 代表使用額度不足
- 請到 Google AI Studio / Cloud 檢查配額與計費設定

---

## 6) 要回報問題時請附上這兩個資訊

1. 後端終端最後一段錯誤訊息
2. `backend/gemini_last_raw.txt` 的內容

這樣可以最快判斷問題。

