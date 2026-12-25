# unit_08_exercise_5.py - 課堂練習 5：單純利用 Selenium 爬取中央氣象署臺北市三時段天氣預報
# 來源：https://www.cwa.gov.tw/V8/C/W/County/County.html?CID=63

import logging
import sys
from pathlib import Path

import pandas as pd
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL = "https://www.cwa.gov.tw/V8/C/W/County/County.html?CID=63"
BASE_DIR = Path(__file__).parent
CSV_PATH = BASE_DIR / "cwa_county_forecast.csv"
LOG_PATH = BASE_DIR / "unit_08_exercise_5.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)


def extract_forecast(driver):
    """從中央氣象署縣市預報頁擷取縣市名稱與三個時段的溫度、體感描述"""
    city = ""
    for sel in ["h2.main-title", ".main-title"]:
        elems = driver.find_elements(By.CSS_SELECTOR, sel)
        for el in elems:
            txt = el.text.strip()
            if txt:
                city = txt.split("-")[-1].strip()
                break
        if city:
            break

    # 頁面有手機版（隱藏）與桌機版（顯示）兩個 ul.to-to，挑選目前可見的那一個
    visible_uls = [
        ul for ul in driver.find_elements(By.CSS_SELECTOR, "ul.to-to") if ul.is_displayed()
    ]
    cards = (
        visible_uls[0].find_elements(By.CSS_SELECTOR, "li")
        if visible_uls
        else driver.find_elements(By.CSS_SELECTOR, "ul.to-to li")
    )

    rows = []
    for card in cards[:3]:
        period = card.find_element(By.CSS_SELECTOR, "span.title").text.strip()
        temperature = card.find_element(By.CSS_SELECTOR, "span.tem-C").text.strip()
        comfort = card.find_element(By.CSS_SELECTOR, "span.text").text.strip()
        rows.append(
            {
                "city": city,
                "period": period,
                "temperature": f"{temperature} °C",
                "comfort": comfort,
            }
        )
    return rows


driver = None
rows = []
try:
    driver = webdriver.Chrome()
    driver.get(URL)
    logging.info("網頁標題：%s", driver.title)
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "ul.to-to li"))
    )
    rows = extract_forecast(driver)
except TimeoutException:
    logging.error("15 秒內沒等到預報資料元素 ul.to-to li")
    sys.exit(1)
except WebDriverException as e:
    logging.error("Selenium 錯誤：%s", e.msg)
    sys.exit(1)
finally:
    if driver:
        driver.quit()

df = pd.DataFrame(rows)
df.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")
logging.info("已存檔 %s：共 %d 筆", CSV_PATH.name, len(df))
print(df.to_string(index=False))
