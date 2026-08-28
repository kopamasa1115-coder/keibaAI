import requests
import pandas as pd
from bs4 import BeautifulSoup
import re
import time
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import re
from pathlib import Path
import traceback

HTML_DIR = Path("C:\\Users\\kopam\\OneDrive\\デスクトップ\\Python\\origin\\", "data", "html")
HTML_RACE_DIR = HTML_DIR / "race"
HTML_HORSE_DIR = HTML_DIR / "horse"


def scrape_kaisai_date(from_, to_)->list[str]:

    kaisai_date_list = []
 
    for date in pd.date_range(from_, to_, freq="MS"):
        year = date.year
        month = date.month

        sUrl_Calendar = f"https://race.netkeiba.com/top/calendar.html?year={year}&month={month}"
        oHeaders_Calendar = {"User-Agent": "Mozilla/5.0"}
        oResponse_Calendar = requests.get(sUrl_Calendar, headers=oHeaders_Calendar)

        oResponse_Calendar.encoding = oResponse_Calendar.apparent_encoding

        oHtml_Calendar = oResponse_Calendar.text

        time.sleep(1)

        soup = BeautifulSoup(oHtml_Calendar, "lxml")
        
        tagList = soup.find("table", class_="Calendar_Table").find_all("a")

        for tag in tagList:

            kaisai_date = re.findall(r"kaisai_date=(\d{8})", tag["href"])[0]
            kaisai_date_list.append(kaisai_date)

    with open(HTML_DIR / "kaisai_date_list.txt", "w") as f:
        f.write("\n".join(kaisai_date_list))

    return kaisai_date_list

def scrape_race_id_list(kaisai_date_list: list[str]) ->list[str]:

    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver_path = ChromeDriverManager().install()

    race_id_list = []

    with webdriver.Chrome(service=Service(driver_path), options=options) as driver:

        for kaisai_date in kaisai_date_list:

            url = f"https://race.netkeiba.com/top/race_list.html?kaisai_date={kaisai_date}"

            try:
                driver.get(url)
                driver.implicitly_wait(10)

                li_list = driver.find_elements(By.CLASS_NAME, "RaceList_DataItem")

                for li in li_list:

                    href = li.find_element(By.TAG_NAME, "a").get_attribute("href")
                    race_id = re.findall(r"race_id=(\d{12})", href)[0]
                    race_id_list.append(race_id)
            except:
                print(f"stopped at {url}")
                print(traceback.format_exc())
                continue

    with open(HTML_DIR / "race_id_list.txt", "w") as f:
        f.write("\n".join(race_id_list))
    return race_id_list

def scrape_html_race(
        race_id_list: list[str], 
        save_dir: Path = HTML_RACE_DIR
)->list[Path]:

    html_path_list = []

    for race_id in race_id_list:

        try:

            filepath = save_dir / f"{race_id}.bin"
            html_path_list.append(filepath)

            if filepath.is_file():

                print(f"skipped: {race_id}")

            else:

                sUrl_Race = f"https://db.netkeiba.com/race/{race_id}/"
                oHeaders_Race = {"User-Agent": "Mozilla/5.0"}
                oResponse_Race = requests.get(sUrl_Race, headers=oHeaders_Race)

                oResponse_Race.encoding = oResponse_Race.apparent_encoding

                time.sleep(1)

                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(oResponse_Race.text)
        except:
            print(f"レース情報の保存時にエラーが発生しました　raceid={race_id}")
            continue
                
    return html_path_list

def scrape_html_horse(
        horse_id_list: list[str], 
        save_dir: Path = HTML_HORSE_DIR, 
        skip: bool = True
)->list[Path]:
    """
    INPUTのHorseIdListを基に、過去の出走情報をBINファイルに保存する関数。
    ※返却値はBINファイルの保存パスリスト
    """
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver_path = ChromeDriverManager().install()

    with webdriver.Chrome(service=Service(driver_path), options=options) as driver:

        html_path_list = []

        for horse_id in horse_id_list:

            try:
                filepath = save_dir / f"{horse_id}.bin"
                html_path_list.append(filepath)

                if filepath.is_file() and skip:
                    None

                else:

                    sUrl_horse = f"https://db.netkeiba.com/horse/{horse_id}/"

                    driver.get(sUrl_horse)
                    driver.implicitly_wait(10)

                    with open(filepath, "w", encoding="utf-8") as f:
                        f.write(driver.page_source)

            except:
                print(f"出走馬情報の保存時にエラーが発生しました　Horseid={horse_id}")
                continue  
                
    return html_path_list

