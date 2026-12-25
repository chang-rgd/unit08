# unit_08_exercise_3.py - 課堂練習 3：檢視 PChome 搜尋頁是否由 JavaScript 動態產生
# 來源：https://24h.pchome.com.tw/search/%E8%80%B3%E6%A9%9F

import re

import requests
from bs4 import BeautifulSoup

URL = "https://24h.pchome.com.tw/search/%E8%80%B3%E6%A9%9F"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Unit08)"
}

try:
    resp = requests.get(URL, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    resp.encoding = "utf-8"
    html = resp.text

    soup = BeautifulSoup(html, "html.parser")
    scripts_text = "\n".join(s.get_text() for s in soup.select("script"))
    for s in soup.select("script, style"):
        s.decompose()
    html_only_text = soup.get_text(" ", strip=True)

    formatted_prices = re.findall(r"\$\d{1,3}(?:,\d{3})+", html_only_text)
    json_prices = re.findall(r'"price"\s*:\s*(\d+)', scripts_text)

    print(f"狀態碼：{resp.status_code}")
    print(f"HTML 標籤內找到的格式化價格（例 $1,690）數量：{len(formatted_prices)}，前 5 筆：{formatted_prices[:5]}")
    print(f"<script> 內找到的 price 數字數量：{len(json_prices)}，前 5 筆：{json_prices[:5]}")
except requests.RequestException as e:
    print(f"連線失敗：{e}")

print("\n課程參考解答：")
print("- 關掉 JS 重新整理後商品列表會消失（JS 動態渲染）")
print("- 純數字價格（例如 1690）在 <script> 裡；格式化價格（例如 $1,690）在 HTML 標籤裡")
