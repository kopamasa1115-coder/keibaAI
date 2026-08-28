import lightgbm as lgb


feature_cols = [
'horse_id',
'date',
'jockey_id',
'trainer_id',
'umaban',
'wakuban',
'tansho_odds',
'popularity',
'impost',
'sex',
'age',
'weight',
'weight_diff',
'race_type',
'around',
'course_len',
'weather',
'ground_state',
'race_class',
'place',
'rank_3races',
'prize_3races',
'rank_5races',
'prize_5races',
'rank_10races',
'prize_10races',
'rank_1000races',
'prize_1000races'
]

evaluation_df = test_df = [
    [
        "race_id",
        "horse_id",
        "target",
        "rank",
        "tansho_odds",
        "popularity"
    ]
].copy()


X = features[feature_cols]
features["target"] = (features["rank"] == 1).astype(int)
features["target"].value_counts()

lgb_train = lgb.Dataset(train_df[feature_cols], train_df["target"])

lgb_test = lgb.Dataset(test_df[feature_cols], test_df["target"])

params = {
    "objective": "binary",
    "metric": "binary_logloss",
    "random_state": 100
}

model = lgb.train(
    params=params,
    train_set=lgb_train,
    valid_sets=[lgb_train, lgb_test],
    callbacks=[lgb.log_evaluation(period=100)]
)

evaluation_df["pred"] = model.predict(test_df[feature_cols])

bet_df = (
    evaluation_df
    .sort_values("pred", ascending=False)
    .groupby("race_id")
    .head(1)
)

bet_df["target"].mean()

return_ = ((bet_df["target"] == 1) * bet_df["tansho_odds"]).sum()

cost = len(bet_df)
