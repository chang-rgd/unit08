# Unit 08：動態網頁爬取

崑山科技大學資訊工程學系 第115學年度 第1學期｜Python 爬蟲實務應用

## 練習清單
- **課堂練習 1**（`unit_08_exercise_1.py`）：使用 `requests` + `BeautifulSoup` 測試 `quotes.toscrape.com/js/`，驗證 `div.quote` 為 0 且資料藏在 `<script> var data`
- **課堂練習 2**（`unit_08_exercise_2.py`）：檢查中央氣象署首頁、維基百科臺南市、政府資料開放平臺 8316 是否由 JS 動態產生
- **課堂練習 3**（`unit_08_exercise_3.py`）：檢查 PChome 搜尋頁是否由 JS 動態產生（純數字價格在 `<script>`，格式化價格在 HTML 標籤）
- **課堂練習 4**（`unit_08_exercise_4.py`）：純 Selenium 爬取 `quotes.toscrape.com/js/` 第一頁全部名言 → `unit_08_quotes_js_page_1.csv`
- **課堂練習 5**（`unit_08_exercise_5.py`）：純 Selenium（有頭模式）爬取中央氣象署臺北市三時段天氣預報 → `cwa_county_forecast.csv`
- **課堂練習 6**（`unit_08_exercise_6.py`）：Selenium 無頭模式（`--headless=new`）爬取中央氣象署預報，成功存截圖到 `screenshots/`，失敗存截圖與 HTML 到 `errors/`
