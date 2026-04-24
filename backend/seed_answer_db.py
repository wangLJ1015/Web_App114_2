import sqlite3
import os

DB_FILE = 'database.sqlite'

def seed_db():
    print("開始寫入測試用假資料 (Seed Data)...")
    
    # 準備一些「解答之書」的經典台詞
    dummy_answers = [
        ("這是一個肯定的答案。",),
        ("現在還不是時候。",),
        ("放手去做吧！",),
        ("你需要再多想一想。",),
        ("順其自然，答案自然會浮現。",),
        ("這件事會為你帶來意想不到的驚喜。",),
        ("重新審視你的目標。",),
        ("答案就在你心中。",),
        ("今天天氣晴，我想要吃蛋餅。",)
    ]

    try:
        # 連線資料庫
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        # 清空舊有的測試資料 (避免重複執行腳本時資料越塞越多)
        cursor.execute('DELETE FROM answers')
        # 重置自動遞增的 ID
        cursor.execute('DELETE FROM sqlite_sequence WHERE name="answers"')

        # 批次插入假資料
        cursor.executemany('''
            INSERT INTO answers (content) VALUES (?)
        ''', dummy_answers)

        # 儲存並關閉
        conn.commit()
        conn.close()
        
        print(f"✅ 成功寫入 {len(dummy_answers)} 筆解答至 answers 資料表！")
    
    except Exception as e:
        print(f"❌ 寫入失敗: {e}")

if __name__ == '__main__':
    if not os.path.exists(DB_FILE):
        print("⚠️ 找不到資料庫檔案，請先執行 python init_db.py")
    else:
        seed_db()
