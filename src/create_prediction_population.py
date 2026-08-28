import re
from bs4 import BeautifulSoup
import requests
import time
import pandas as pd
import scraping
from pathlib import Path

POPULATION_DIR = Path("C:\\Users\\kopam\\OneDrive\\デスクトップ\\Python\\origin\\", "data", "prediction_population")

def scrape_horse_id_list(race_id: str) -> list[str]:

    url = f"https://race.netkeiba.com/race/shutuba.html?race_id={race_id}&rf=race_list"
    oHeaders_Race = {"User-Agent": "Mozilla/5.0"}
    oResponse_Race = requests.get(url, headers=oHeaders_Race)

    oResponse_Race.encoding = oResponse_Race.apparent_encoding

    oHtml_Race = oResponse_Race.text

    time.sleep(1)

    soup = BeautifulSoup(oHtml_Race, "lxml")
    
    td_List = soup.findAll("td", class_="HorseInfo")

    horse_id_list = []

    for td in td_List:

        horse_id = re.findall(r"\d{10}", td.find("a")["href"])[0]
        horse_id_list.append(horse_id)

    return horse_id_list

def create(
        kaisai_date: str,
        save_dir: Path = POPULATION_DIR,
        save_filename: str = "population.csv"
) -> pd.DateFrame:
    """
    開催日のレース情報を取得し、出走馬のHorseID一覧をDF化する関数。
    ※DFの内容は（Date（開催日）、RaceID、HorseID）
    """

    race_id_list = scraping.scrape_race_id_list([kaisai_date])

    dfs = {}

    for race_id in race_id_list:
        horse_id_list = scrape_horse_id_list(race_id)
        time.sleep(1)
        if len(horse_id_list) != 0:
            df = pd.DataFrame(
                {"date": kaisai_date, "race_id": race_id, "horse_id": horse_id_list}
            )
            dfs[race_id] = df        

    concat_df = pd.concat(dfs.values())
    concat_df["date"] = pd.to_datetime(concat_df["date"], format="%Y%m%d")
    concat_df.to_csv(save_dir / save_filename, index=False, sep="\t")

    return concat_df


