from pathlib import Path

from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
from dotenv import load_dotenv

from ai.gemini_client import (
    DEFAULT_EXPLANATION,
    QUOTA_EXPLANATION,
    generate_category_and_explanation,
)

# region agent log
def _debug_log_path_app() -> Path:
    # backend/app.py -> repo root
    return Path(__file__).resolve().parent.parent / ".cursor" / "debug-772e5e.log"


def _agent_debug_app(message: str, hypothesis_id: str, data: dict) -> None:
    import json
    import time

    entry = {
        "sessionId": "772e5e",
        "timestamp": int(time.time() * 1000),
        "location": "app.py:get_answer",
        "message": message,
        "hypothesisId": hypothesis_id,
        "data": data,
    }
    try:
        log_path = _debug_log_path_app()
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(log_path, "a", encoding="utf-8") as _df:
            _df.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        pass


# endregion

# 總之是一個輕量級伺服器
app = Flask(__name__)
# 無論從哪個工作目錄啟動，都從 backend/.env 載入（避免找不到 GEMINI_API_KEY）
load_dotenv(Path(__file__).resolve().parent / ".env")
# 允許前端 Vue (localhost:5173) 跨域請求
# 這裡要記得改，不然會出事
# 要限制能夠跨域請求的只有我們設計的前端
CORS(app)

# connect database
DB_FILE = 'database.sqlite'

def get_db_connection():
    """建立並回傳資料庫連線"""
    conn = sqlite3.connect(DB_FILE)
    # 讓 SQLite 回傳的資料可以像字典一樣透過 Key 讀取
    # change tuple into dictionary
    conn.row_factory = sqlite3.Row
    # open foreign_keys function
    conn.execute('PRAGMA foreign_keys = ON;')
    return conn

# 定義 API 路由：接收 POST 請求
# POST for deliver data
@app.route('/api/answer', methods=['POST'])
def get_answer():
    print("RECIEVE POST")
    # 1. 接收前端傳來的資料
    data = request.get_json(silent=True) or {}
    question = data.get('question', '').strip()

    # 防呆機制：如果沒有輸入問題，直接退回
    if not question:
        return jsonify({"success": False, "message": "請輸入你想問的問題喔！"}), 400
    
    # 2. 資料庫拿資料
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 1. 抽答案：從 answers 表隨機撈取一個解答
        cursor.execute('SELECT id, content FROM answers ORDER BY RANDOM() LIMIT 1')
        answer_row = cursor.fetchone()
        
        if not answer_row:
            return jsonify({"success": False, "message": "解答庫目前是空的喔！"}), 500
            
        answer_id = answer_row['id']
        answer_content = answer_row['content']

        # 2. 透過 Gemini 生成分類與解釋（若失敗會在函式內 fallback）
        category, ai_explanation = generate_category_and_explanation(question, answer_content)
        # region agent log
        _agent_debug_app(
            "after_generate_category_and_explanation",
            "H4",
            {
                "expl_len": len(ai_explanation or ""),
                "is_default_expl": (ai_explanation == DEFAULT_EXPLANATION),
                "is_quota_expl": (ai_explanation == QUOTA_EXPLANATION),
                "category": category,
            },
        )
        # endregion

        # 3. 存問題：將使用者的問題與分類寫入 questions 表
        cursor.execute('INSERT INTO questions (content, category) VALUES (?, ?)', (question, category))
        question_id = cursor.lastrowid  # 取得資料庫剛剛自動生成的 question_id

        # 4. 存紀錄：將 question_id, answer_id 與解釋寫入 history 表
        cursor.execute('''
            INSERT INTO history (question_id, answer_id, ai_explanation)
            VALUES (?, ?, ?)
        ''', (question_id, answer_id, ai_explanation))

        # 5. 算熱度：更新 category_stats 表 (統計問題類別熱度)
        # 這裡使用超好用的 UPSERT 語法：如果分類已存在就 count + 1，不存在就新增一筆並設為 1
        # Since we set category_name as UNIQUE, there should only one same category
        # so when we want to add same category count, it will cause conflict
        # ON CONFLICT will stop from warning and crash, and keep doing
        # when conflict, do update.
        cursor.execute('''
            INSERT INTO category_stats (category_name, count) 
            VALUES (?, 1)
            ON CONFLICT(category_name) 
            DO UPDATE SET count = count + 1, updated_at = CURRENT_TIMESTAMP
        ''', (category,))

        # 6. 🌟 任務完成，將所有變更正式寫入資料庫
        conn.commit()

        # 7. 把做好的完整餐點端回去給前端
        # Frontend currently expects flat keys: answer / explanation / category.
        # Keep legacy nested payload as well for backward compatibility.
        payload = {
            "question_id": question_id,
            "question": question,
            "answer_id": answer_id,
            "answer": answer_content,
            "category": category,
            "explanation": ai_explanation,
            "ai_explanation": ai_explanation
        }
        return jsonify({
            "success": True,
            "message": "ok",
            **payload,
            "data": payload
        }), 200

    except Exception as e:
        # region agent log
        _agent_debug_app(
            "answer_route_exception",
            "H5",
            {"err_type": type(e).__name__, "err_msg": str(e)[:300]},
        )
        # endregion
        # 如果中間有任何步驟出錯（例如外鍵對不起來），就退回所有操作，保護資料庫
        conn.rollback()
        return jsonify({"success": False, "message": f"伺服器發生錯誤：{str(e)}"}), 500
        
    finally:
        # 無論成功失敗，都安全關閉連線
        conn.close()

@app.route('/api/hot-topics', methods=['GET'])
def get_hot_topics():
    limit = request.args.get('limit', default=5, type=int)
    if limit is None or limit <= 0:
        limit = 5

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            SELECT category_name, count
            FROM category_stats
            ORDER BY count DESC, updated_at DESC
            LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()

        topics = [
            {
                "category": row["category_name"],
                "count": row["count"]
            }
            for row in rows
        ]
        return jsonify({
            "success": True,
            "message": "ok",
            "data": topics
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": f"伺服器發生錯誤：{str(e)}"}), 500
    finally:
        conn.close()


@app.route('/api/history', methods=['GET'])
def get_history():
    limit = request.args.get('limit', default=10, type=int)
    if limit is None or limit <= 0:
        limit = 10

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            SELECT
                h.id AS history_id,
                q.content AS question,
                q.category AS category,
                a.content AS answer,
                h.ai_explanation AS explanation,
                h.created_at AS created_at
            FROM history h
            INNER JOIN questions q ON h.question_id = q.id
            INNER JOIN answers a ON h.answer_id = a.id
            ORDER BY h.created_at DESC, h.id DESC
            LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()

        history = [
            {
                "history_id": row["history_id"],
                "question": row["question"],
                "category": row["category"],
                "answer": row["answer"],
                "explanation": row["explanation"],
                "created_at": row["created_at"]
            }
            for row in rows
        ]
        return jsonify({
            "success": True,
            "message": "ok",
            "data": history
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": f"伺服器發生錯誤：{str(e)}"}), 500
    finally:
        conn.close()

if __name__ == '__main__':
    # IMPORTANT remember to switch back to debug = false when online
    print("Flask！正在監聽 port 5001...")
    app.run(port=5001, debug=True)
