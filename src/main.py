import scraping as scraping
from pathlib import Path
import create_rawdf as create_rawdf
import preprocessing
from feature_engineering import FeatureCreator
from feature_engineering import PredictionFeatureCreator
import create_prediction_population
import prediction
import pandas as pd
from train import Trainer

DATA_DIR = Path("C:\\Users\\kopam\\OneDrive\\デスクトップ\\Python\\origin\\", "data")
HTML_DIR = DATA_DIR / "html"
HTML_RACE_DIR = HTML_DIR / "race"
HTML_HORSE_DIR = HTML_DIR / "horse"
RAWDF_DIR = DATA_DIR / "rawdf"

SCRAPING_RACE_SKIP = True
SCRAPING_HORSE_SKIP = False
RAWDF_RESULTS_SKIP = True
RAWDF_INFO_SKIP = True
RAWDF_HORSE_SKIP = True
PROCESS_RESULTS_SKIP = False
PROCESS_INFO_SKIP = True
PROCESS_HORSE_SKIP = True

# 学習用情報取得
# １．指定期間内のレース日一覧を取得
if SCRAPING_RACE_SKIP != True:
    kaisai_date_list = scraping.scrape_kaisai_date(
        from_="2025-01", 
        to_="2026-08"
        )
    print("１．scrape_kaisai_date完了")
else:
    print("１．scrape_kaisai_dateスキップ")

# ２．１の結果を基に開催されたレースのレースID一覧を取得
if SCRAPING_RACE_SKIP != True:
    race_id_list = scraping.scrape_race_id_list(
        kaisai_date_list=kaisai_date_list
        )
    print("２．scrape_race_id_list完了")
else:
    print("２．scrape_race_id_listスキップ")

html_path_list = []

# ３．２の結果を基にレース結果を取得
if SCRAPING_RACE_SKIP != True:
    html_path_list = scraping.scrape_html_race(
        race_id_list=race_id_list
        )
    print("３．scrape_html_race完了")
else:
    print("３．scrape_html_raceスキップ")


# スクレイピングを実行していない場合、ファイル一覧を取得
if SCRAPING_RACE_SKIP:
    html_path_list = list(HTML_RACE_DIR.glob("*.bin"))

# ４．３の結果を基にレース結果をDF・ファイル（RAWDF / results.csv）に加工
if RAWDF_RESULTS_SKIP != True:
    results = create_rawdf.create_results(
        html_path_list=html_path_list, 
        )
    print("４．create_results完了")
else:
    print("４．create_resultsスキップ")


# ５．４の結果を基にレース結果情報をAIが読み込める形式に加工
if PROCESS_RESULTS_SKIP != True:
    results_preprocessed = preprocessing.process_results()
    print("５．process_results完了")
else:
    print("５．process_resultsスキップ")

# ６．３の結果を基にレース情報（天気、レース場情報）をDF・ファイル（RAWDF / race_info.csv）に加工
if RAWDF_INFO_SKIP != True:
    race_info_results = create_rawdf.craete_race_info(
        html_path_list=html_path_list
    )
    print("６．craete_race_info完了")
else:
    print("６．craete_race_infoスキップ")


# ７．５の結果を基にレース情報をAIが読み込める形式に加工
if PROCESS_INFO_SKIP != True:
    race_info_results_preprocessed = preprocessing.process_race_info()
    print("７．process_race_info完了")
else:
    print("７．process_race_infoスキップ")

# ８．４の結果を基に出走馬情報を取得
if SCRAPING_HORSE_SKIP != True:
    if RAWDF_RESULTS_SKIP:
        results = pd.read_csv(RAWDF_DIR / "results.csv", sep = "\t")

    horse_id_list = results["horse_id"].unique()
    print(len(horse_id_list))
    html_paths_horse = scraping.scrape_html_horse(
        horse_id_list=horse_id_list, 
        skip=True
        )
    print("８．scrape_html_horse完了")
else:
    print("８．scrape_html_horseスキップ")

# ９．７の結果を基に出走馬情報をDFに加工
if SCRAPING_HORSE_SKIP:
    html_paths_horse = list(HTML_HORSE_DIR.glob("*.bin"))

if RAWDF_HORSE_SKIP != True:
    horse_results = create_rawdf.create_horse_results(
        html_path_list=html_paths_horse 
        )
    print("９．create_horse_results完了")
else:
    print("９．create_horse_resultsスキップ")

# １０．８の結果を基に出走馬情報をAIが読み込める形式に加工
if PROCESS_HORSE_SKIP != True:
    results_horse_preprocessed = preprocessing.process_horse_results()
    print("１０．process_horse_results完了")
else:
    print("１０．process_horse_resultsスキップ")

# １１．これまでの情報をマージしてAI読み込み用ファイルを作成
fc = FeatureCreator()
features = fc.create_features()
print("１１．create_features完了")

# １２．これまでの情報をマージしてAI読み込み用ファイルを作成
train = Trainer()
features = train.ran(test_start_date="20260827")
print("１２．train.ran完了")


# # 予想準備開始
# # 開催日を指定
# kaisai_date="20260829"
# # 開催日のレース一覧を取得し、全出走馬のHorseIDをファイル保存＆DF化（prediction_population/population.csv）
# prediction_population = create_prediction_population.create(kaisai_date=kaisai_date)
# # 全出走馬の過去出走情報BINファイルを最新化
# html_path_horse = scraping.scrape_html_horse(
#     horse_id_list=prediction_population["horse_id"].unique(),
#     skip=True
# )
# # 全出走馬の過去出走情報BINファイルを読みこみ、まとめたファイルを保存（rawdf/horse_results_prediction.csv）
# horse_results_prediction = create_rawdf.create_horse_results(
#     html_path_list=html_path_horse, 
#     save_filename="horse_results_prediction.csv"
# )
# # 全出走馬の過去出走情報をAIが読み込める形式に加工し、保存（01_preprocessed/horse_results_prediction.csv）
# horse_results_preprocessed = preprocessing.process_horse_results(
#     save_filename="horse_results_prediction.csv"
# )

# pfc = PredictionFeatureCreator()

# for race_id in prediction_population["race_id"].unique():
#     features = pfc.create_features(
#         race_id=race_id, 
#         skip_agg_horse=False
#     )

# prediction_df = prediction.predict()