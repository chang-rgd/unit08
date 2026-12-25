# unit_08_exercise_1.py - 課堂練習 1：利用 requests 與 BS4 爬取 quotes.toscrape.com/js/ 並觀察為何抓不到
# 來源：https://quotes.toscrape.com/js/

import requests
from bs4 import BeautifulSoup

URL = "https://quotes.toscrape.com/js/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Unit08)"
}

resp = requests.get(URL, headers=HEADERS, timeout=10)
resp.raise_for_status()

soup = BeautifulSoup(resp.text, "html.parser")
cards = soup.select("div.quote")

print(f"狀態碼：{resp.status_code}")
print(f"使用 requests + BS4 抓到的 div.quote 數量：{len(cards)}")
print(f"原始 HTML 是否包含 'var data'：{'var data' in resp.text}")
print("說明：quotes.toscrape.com/js/ 的名言資料是由 JavaScript 動態渲染（原始碼中藏在 <script> 的 var data），")
print("      requests 不會執行 JavaScript，因此 BS4 找不到 div.quote，需改用 Selenium 或直接解析 <script> JSON。")
