# unit_08_exercise_6.py - 課堂練習 6：Selenium 無頭模式爬取中央氣象署臺北市預報，並留存截圖與錯誤證據
# 來源：https://www.cwa.gov.tw/V8/C/W/County/County.html?CID=63

import logging
import sys
from datetime import datetime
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
SHOT_DIR = BASE_DIR / "screenshots"
ERROR_DIR = BASE_DIR / "errors"
LOG_PATH = BASE_DIR / "unit_08_exercise_6.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)


def save_evidence(driver, label):
    """失敗時留下截圖與 HTML 原始碼"""
    ERROR_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    prefix = ERROR_DIR / f"{label}_{stamp}"
    driver.save_screenshot(str(prefix.with_suffix(".png")))
    prefix.with_suffix(".html").write_text(driver.page_source, encoding="utf-8")
    logging.error("證據已存：%s.png／.html（網址 %s）", prefix.name, driver.current_url)
    return prefix


def extract_forecast(driver):
    city = ""
    for sel in ["h2.main-title", ".main-title"]:
        for el in driver.find_elements(By.CSS_SELECTOR, sel):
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


options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--window-size=1280,900")

driver = None
rows = []
try:
    driver = webdriver.Chrome(options=options)
    driver.get(URL)
    logging.info("網頁標題：%s", driver.title)
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "ul.to-to li"))
    )

    rows = extract_forecast(driver)
    if not rows:
        raise TimeoutException("找不到預報卡片內容")

    # 成功：存一張截圖到 screenshots/
    SHOT_DIR.mkdir(exist_ok=True)
    ok_png = SHOT_DIR / f"cwa_ok_{datetime.now():%Y%m%d_%H%M%S}.png"
    driver.save_screenshot(str(ok_png))
    logging.info("成功截圖已存：%s", ok_png)
except TimeoutException:
    logging.error("等待預報資料逾時 → 留下證據")
    if driver:
        save_evidence(driver, "timeout_cwa")
    sys.exit(1)
except WebDriverException as e:
    logging.error("Selenium 錯誤：%s", e.msg)
    if driver:
        save_evidence(driver, "webdriver_error")
    sys.exit(1)
finally:
    if driver:
        driver.quit()

df = pd.DataFrame(rows)
df.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")
logging.info("已存檔 %s：共 %d 筆", CSV_PATH.name, len(df))
print(df.to_string(index=False))
