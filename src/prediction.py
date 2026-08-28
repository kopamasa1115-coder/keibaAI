import pickle
from pathlib import Path
import pandas as pd
import yaml

DATA_DIR = Path("C:\\Users\\kopam\\OneDrive\\デスクトップ\\Python\\origin\\", "data")
MODEL_DIR = DATA_DIR / "03_train"
OUTPUT_DIR = DATA_DIR / "04_predict"

def predict(
    features: pd.DataFrame,
    model_filepath: Path = MODEL_DIR / "model.pkl",
    config_filepath: Path = "config.yaml",
    output_dir: Path = OUTPUT_DIR,
    output_filename: Path = "predict.csv"
):
    with open(config_filepath, "r") as f:
        feature_cols = yaml.safe_load(f)["features"]
    with open(model_filepath, "rb") as f:
        model = pickle.load(f)
    prediction_df = features[
        [
            "race_id", 
            "umaban", 
            "tansho_odds", 
            "popularity"
        ]
    ].copy()

    prediction_df["pred"] = model.predict(features[feature_cols])

    prediction_df.to_csv(output_dir / output_filename, sep="\t", index=False)

    return prediction_df.sort_values("pred", ascending=False)
