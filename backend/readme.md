具體改動：
更改架構、使用方法
新增資料庫
新增後端粗架構

後端改成使用python + flask
資料庫用 sqlite

測試方法如下

安裝所需套件
`pip install -r requirements.txt`

重新設置假資料庫
`python3 init_db.py`
`python3 seed_answer_db.py`

開跑後端
`python3 app.py`

此時會卡在flask，開啟另一個分頁輸入下面東東來模擬前端請求
```
curl -X POST http://127.0.0.1:5001/api/answer \
     -H "Content-Type: application/json" \
     -d '{"question": "測試"}'
```

痾對就這樣
