import sqlite3
import os

# 定義資料庫檔案名稱
DB_FILE = 'database.sqlite'

def init_db():
    print("開始建置 SQLite 資料庫與資料表...")
    
    # 建立與資料庫的連線 (如果檔案不存在，會自動建立)
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()

        # 啟用外鍵支援 (SQLite 預設是關閉的)
        cursor.execute('PRAGMA foreign_keys = ON;')

        # 1. 建立 questions 表 (儲存使用者問題與分類)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                category TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 2. 建立 answers 表 (儲存解答庫內容)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL
            )
        ''')

        # 3. 建立 history 表 (儲存使用者每次詢問紀錄)
        # 包含 question_id 和 answer_id 作為外鍵連回 questions 與 answers 表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_id INTEGER NOT NULL,
                answer_id INTEGER NOT NULL,
                ai_explanation TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (question_id) REFERENCES questions (id),
                FOREIGN KEY (answer_id) REFERENCES answers (id)
            )
        ''')

        # 4. 建立 category_stats 表 (統計問題類別熱度)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS category_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_name TEXT NOT NULL UNIQUE,
                count INTEGER DEFAULT 0,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        
        print(f"✅ 資料庫與四張資料表建置成功！檔案位置: {os.path.abspath(DB_FILE)}")

if __name__ == '__main__':
    init_db()

