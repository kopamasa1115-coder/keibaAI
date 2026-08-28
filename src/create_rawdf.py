from pathlib import Path
from io import StringIO
import pandas as pd
from bs4 import BeautifulSoup
import re

RAWDF_DIR = Path("C:\\Users\\kopam\\OneDrive\\デスクトップ\\Python\\origin\\", "data", "rawdf")

def create_results(
        html_path_list: list[Path],
        save_dir: Path = RAWDF_DIR,
        save_filename : str = "results.csv"
        )->pd.DataFrame:
    """
    RaceページのHTMLを読み込んでレース結果テーブルに加工する関数。
    """
    
    dfs = {}

    for html_path in html_path_list:

        with open(html_path, "rb") as f:

            try:

                race_id = html_path.stem

                html = f.read().decode("UTF-8")

                df = pd.read_html(StringIO(html))[0]

                soup = BeautifulSoup(html, "lxml").find(
                    "table", class_="race_table_01 nk_tb_common"
                )

                #horseid列追加
                tagList = soup.find_all("a", href=re.compile(r"^/horse/"))

                horse_id_list = []

                for tag in tagList:

                    horse_id = re.findall(r"\d{10}", tag["href"])[0]
                    horse_id_list.append(horse_id)

                df["horse_id"] = horse_id_list

                #jockeyid列追加
                tagList = soup.find_all("a", href=re.compile(r"^/jockey/"))
                jockey_id_list = []

                for tag in tagList:

                    jockey_id = re.findall(r"\d{5}", tag["href"])[0]
                    jockey_id_list.append(jockey_id)

                df["jockey_id"] = jockey_id_list

                #trainerid列追加
                tagList = soup.find_all("a", href=re.compile(r"^/trainer/"))
                trainer_id_list = []

                for tag in tagList:

                    trainer_id = re.findall(r"\d{5}", tag["href"])[0]
                    trainer_id_list.append(trainer_id)

                df["trainer_id"] = trainer_id_list

                #ownerid列追加
                tagList = soup.find_all("a", href=re.compile(r"^/owner/"))
                owner_id_list = []

                for tag in tagList:

                    owner_id = re.findall(r"\d{6}", tag["href"])[0]
                    owner_id_list.append(owner_id)

                df["owner_id"] = owner_id_list

                df.index = [race_id] * len(df)
                dfs[race_id] = df

            except (IndexError, ValueError) as e:
                print(f"レース結果情報の加工時にエラーが発生しました　raceid={race_id}")
                continue

    concat_df = pd.concat(dfs.values())
    concat_df.index.name = "race_id"
    concat_df.columns = concat_df.columns.str.replace(" ","")
    concat_df.to_csv(save_dir / save_filename, sep="\t")

    return concat_df.reset_index()

def create_horse_results(
        html_path_list: list[Path],
        save_dir: Path = RAWDF_DIR,
        save_filename : str = "horse_results.csv"
        ) -> pd.DataFrame:
    """
    HorseページのHTMLを読み込んで馬の過去成績テーブルに加工する関数。
    """
    
    dfs = {}

    for html_path in html_path_list:

        with open(html_path, "rb") as f:

            try:

                horse_id = html_path.stem

                html = f.read().decode("UTF-8")
                df = pd.read_html(StringIO(html))[3]

                if df.columns[0] == "受賞歴":

                    df = pd.read_html(StringIO(html))[4]

                elif df.columns[0] == 0:

                    continue

                df.index = [horse_id] * len(df)
                dfs[horse_id] = df

            except (IndexError, ValueError) as e:
                print(f"{horse_id} is Error")
                continue

    concat_df = pd.concat(dfs.values())
    concat_df.index.name = "horse_id"
    concat_df.columns = concat_df.columns.str.replace(" ","")
    concat_df.to_csv(save_dir / save_filename, sep="\t")

    return concat_df.reset_index()

def craete_race_info(
    html_path_list: list[Path],
    save_dir: Path = RAWDF_DIR,
    save_filename: str = "race_info.csv"    
) ->pd.DataFrame:

    dfs = {}

    for html_path in html_path_list:

        with open(html_path, "rb") as f:
            try:

                html = f.read().decode("UTF-8")

                soup = BeautifulSoup(html, "lxml").find("div", class_="data_intro")

                info_dict = {}

                info_dict["title"] = soup.find("h1").text
                p_list = soup.find_all("p")

                info_dict["info1"] = re.findall(
                    r"[\w:]+", p_list[0].text.replace(" ","")
                )

                info_dict["info2"] = re.findall(r"\w+", p_list[1].text)

                df = pd.DataFrame().from_dict(info_dict, orient="index").T

                race_id = html_path.stem
                df.index = [race_id] * len(df)
                dfs[race_id] = df
                
            except (IndexError, ValueError) as e:
                print(f"table not found at {race_id}")
                continue

    concat_df = pd.concat(dfs.values())
    concat_df.index.name = "race_id"
    concat_df.columns = concat_df.columns.str.replace(" ","")

    concat_df.to_csv(save_dir / save_filename, sep="\t")

    return concat_df.reset_index()


    