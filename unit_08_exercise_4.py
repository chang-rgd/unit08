# unit_08_exercise_4.py - 課堂練習 4：單純利用 Selenium 爬取 Quotes to Scrape JS 第一頁名言並存成 CSV
# 來源：https://quotes.toscrape.com/js/

import logging
import sys
from pathlib import Path

import pandas as pd
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL = "https://quotes.toscrape.com/js/"
BASE_DIR = Path(__file__).parent
CSV_PATH = BASE_DIR / "unit_08_quotes_js_page_1.csv"
LOG_PATH = BASE_DIR / "unit_08_exercise_4.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--window-size=1280,900")

driver = None
rows = []
try:
    # Step 1: 開啟瀏覽器
    driver = webdriver.Chrome(options=options)
    # Step 2: 開啟網頁
    driver.get(URL)
    logging.info("網頁標題：%s", driver.title)
    # Step 3: 等待名言卡片出現
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.quote"))
    )
    # Step 4: 純 Selenium 找元素、取值
    cards = driver.find_elements(By.CSS_SELECTOR, "div.quote")
    logging.info("共找到 %d 張名言卡片", len(cards))
    for card in cards:
        quote = card.find_element(By.CSS_SELECTOR, "span.text").text
        author = card.find_element(By.CSS_SELECTOR, "small.author").text
        tags = ";".join(t.text for t in card.find_elements(By.CSS_SELECTOR, "a.tag"))
        rows.append({"quote": quote, "author": author, "tags": tags})
except TimeoutException:
    logging.error("10 秒內沒等到 div.quote")
    sys.exit(1)
except WebDriverException as e:
    logging.error("Selenium 錯誤：%s", e.msg)
    sys.exit(1)
finally:
    # Step 5: 關閉瀏覽器
    if driver:
        driver.quit()

df = pd.DataFrame(rows)
df.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")
logging.info("已存檔 %s：共 %d 筆", CSV_PATH.name, len(df))
print(df.head(3).to_string(index=False))
