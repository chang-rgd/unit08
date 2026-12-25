# unit_08_exercise_2.py - 課堂練習 2：檢視三個網站是否由 JavaScript 動態產生內容

import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Unit08)"
}

TARGETS = [
    ("中央氣象署首頁", "https://www.cwa.gov.tw/V8/C/", "縣市預報", "不是 JS 產生（或部分動態區塊由 JS 補上；課程參考解答：不是 JS 產生）"),
    ("維基百科-臺南市", "https://zh.wikipedia.org/zh-tw/%E8%87%BA%E5%8D%97%E5%B8%82", "臺南市", "不是 JS 產生"),
    ("政府資料開放平臺 8316", "https://data.gov.tw/dataset/8316", "自來水生活用水量統計", "JS 產生"),
]

for name, url, keyword, note in TARGETS:
    print(f"=== {name} ===")
    print(f"URL：{url}")
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "html.parser")
        body_text = soup.body.get_text(" ", strip=True) if soup.body else ""
        # 移除 <script> 後再看純 HTML 標籤文字是否含關鍵字
        for s in soup.select("script, style"):
            s.decompose()
        visible_text = soup.body.get_text(" ", strip=True) if soup.body else ""
        in_raw = keyword in resp.text
        in_visible = keyword in visible_text
        print(f"狀態碼：{resp.status_code} | 原始碼含「{keyword}」：{in_raw} | 移除 script 後含關鍵字：{in_visible}")
    except requests.RequestException as e:
        print(f"請求失敗：{e}")
    print(f"課程參考結論：{note}\n")
