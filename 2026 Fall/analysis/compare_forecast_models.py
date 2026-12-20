"""Compare forecast algorithms on the exact saved Q2 price-only backtest."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from forecast_home_prices import OUT, HPI_LAG, inputs, predict

PRICE_FEATURES = ["hpi_1m", "hpi_3m", "hpi_12m", "season_sin", "season_cos"]
MATCH_FEATURES = PRICE_FEATURES + ["mortgage_rate", "mortgage_change_3m",
                                  "unemployment_change_3m", "inflation_yoy",
                                  "payroll_growth_yoy"]


def main():
    frame, price = inputs()
    previous = pd.read_csv(OUT / "predictions.csv")
    scores = []
    for row in previous.itertuples(index=False):
        horizon = row.horizon
        origin = pd.Period(row.origin, freq="M")
        target = f"next_{horizon}m"
        frame[target] = 100 * np.expm1((pd.Series(price).shift(-horizon) - price) / 100).to_numpy()
        eligible = frame.dropna(subset=[*MATCH_FEATURES, target])
        train = eligible.loc[:origin - horizon - HPI_LAG]
        current = eligible.loc[origin]
        linear = predict(train, PRICE_FEATURES, current, target)
        assert len(train) == row.training_n and str(train.index.max()) == row.last_training_origin
        assert np.isclose(linear, row.prices_only) and np.isclose(current[target], row.actual)
        x, y = train[PRICE_FEATURES], train[target].gt(0)
        predictors = {
            "Logistic regression": make_pipeline(StandardScaler(), LogisticRegression()),
            "Random forest": RandomForestClassifier(n_estimators=100, max_depth=4, min_samples_leaf=10,
                                                     random_state=42),
        }
        up = {"Linear regression": linear > 0}
        for label, model in predictors.items():
            model.fit(x, y)
            up[label] = bool(model.predict(eligible.loc[[origin], PRICE_FEATURES])[0])
        scores.extend(dict(horizon=horizon, origin=str(origin), model=label, predicted_up=direction,
                           actual_up=row.actual > 0) for label, direction in up.items())
    predictions = pd.DataFrame(scores)
    predictions.to_csv(OUT / "algorithm_predictions.csv", index=False)
    summary = []
    for (horizon, model), group in predictions.groupby(["horizon", "model"], sort=False):
        up = group.actual_up
        hit = group.actual_up.eq(group.predicted_up)
        up_accuracy, down_accuracy = hit[up].mean(), hit[~up].mean()
        summary.append(dict(horizon=horizon, model=model, n=len(group), direction_accuracy=hit.mean(),
                            up_accuracy=up_accuracy, down_accuracy=down_accuracy,
                            balanced_accuracy=(up_accuracy + down_accuracy) / 2))
    result = pd.DataFrame(summary)
    result.to_csv(OUT / "algorithm_summary.csv", index=False)
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
