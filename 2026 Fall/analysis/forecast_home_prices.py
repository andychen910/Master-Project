"""Compare expanding-window national Case-Shiller direction and growth forecasts."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "output/mortgage/forecast"
HPI_LAG = 3
MIN_TRAINING = 120
FIRST_FORECAST = "2005-01"


def inputs():
    monthly = pd.read_csv(HERE.parent / "data_prep/output/national_monthly_analysis.csv",
                          parse_dates=["date"]).set_index("date").sort_index().asfreq("MS")
    weekly = pd.read_csv(HERE.parents[1] / "dataset/official/mortgage30us.csv",
                         parse_dates=["observation_date"]).set_index("observation_date")
    quotes = weekly.MORTGAGE30US.resample("MS")
    mortgage = quotes.mean().where(quotes.count() >= 4)
    frame = pd.DataFrame(index=monthly.index)
    log_price = 100 * np.log(monthly.CSUSHPINSA)
    for months in (1, 3, 12):
        frame[f"hpi_{months}m"] = log_price.diff(months).shift(HPI_LAG)
    frame["mortgage_rate"] = mortgage
    frame["mortgage_change_3m"] = mortgage.diff(3)
    frame["unemployment_change_3m"] = monthly.UNRATE.diff(3).shift(2)
    frame["inflation_yoy"] = (100 * np.log(monthly.CPIAUCSL).diff(12)).shift(2)
    frame["payroll_growth_yoy"] = (100 * np.log(monthly.PAYEMS).diff(12)).shift(2)
    frame["season_sin"] = np.sin(2 * np.pi * frame.index.month / 12)
    frame["season_cos"] = np.cos(2 * np.pi * frame.index.month / 12)
    frame.index = frame.index.to_period("M")
    return frame, log_price.to_numpy()


def predict(train, features, current, target):
    x = train[features].to_numpy()
    design = np.column_stack([np.ones(len(x)), x])
    coefficients, _, rank, _ = np.linalg.lstsq(design, train[target], rcond=None)
    if rank != design.shape[1]:
        raise ValueError("Forecast design is rank deficient")
    return float(np.r_[1.0, current[features].to_numpy(dtype=float)] @ coefficients)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frame, price = inputs()
    baseline = ["hpi_1m", "hpi_3m", "hpi_12m", "season_sin", "season_cos"]
    expanded = baseline + ["mortgage_rate", "mortgage_change_3m", "unemployment_change_3m",
                           "inflation_yoy", "payroll_growth_yoy"]
    results = []
    for horizon in (6, 12):
        target = f"next_{horizon}m"
        frame[target] = np.expm1((pd.Series(price).shift(-horizon) - price) / 100).to_numpy() * 100
        eligible = frame.dropna(subset=[*expanded, target])
        for origin, current in eligible.loc[FIRST_FORECAST:].iterrows():
            last_train = origin - horizon - HPI_LAG
            training = eligible.loc[:last_train]
            if len(training) < MIN_TRAINING:
                continue
            assert training.index.max() + horizon + HPI_LAG <= origin
            results.append(dict(horizon=horizon, origin=str(origin), target_month=str(origin + horizon),
                                last_training_origin=str(training.index.max()), training_n=len(training),
                                actual=float(current[target]),
                                prices_only=predict(training, baseline, current, target),
                                prices_and_indicators=predict(training, expanded, current, target)))
    predictions = pd.DataFrame(results)
    predictions.to_csv(OUT / "predictions.csv", index=False)
    metrics = []
    for horizon, rows in predictions.groupby("horizon"):
        up = rows.actual.gt(0)
        for model in ("prices_only", "prices_and_indicators", "always_up"):
            predicted_up = (rows[model] > 0) if model != "always_up" else pd.Series(True, index=rows.index)
            error = rows[model] - rows.actual if model != "always_up" else None
            up_accuracy = float(predicted_up[up].mean())
            down_accuracy = float((~predicted_up[~up]).mean())
            metrics.append(dict(horizon=horizon, model=model, n=len(rows), first=rows.origin.min(),
                                last=rows.origin.max(), up_months=int(up.sum()), down_months=int((~up).sum()),
                                mae=float(error.abs().mean()) if error is not None else None,
                                rmse=float(np.sqrt((error**2).mean())) if error is not None else None,
                                direction_accuracy=float((predicted_up == up).mean()),
                                up_accuracy=up_accuracy, down_accuracy=down_accuracy,
                                balanced_accuracy=(up_accuracy+down_accuracy)/2))
    summary = pd.DataFrame(metrics)
    summary.to_csv(OUT / "summary.csv", index=False)
    fig, axes = plt.subplots(2, 1, figsize=(11, 7), layout="constrained")
    for ax, (horizon, rows) in zip(axes, predictions.groupby("horizon")):
        dates = pd.to_datetime(rows.origin)
        for col, label, color in [("actual", "Actual", "#232d3b"),
                                  ("prices_only", "Past prices", "#416bc0"),
                                  ("prices_and_indicators", "Past prices + indicators", "#a64a31")]:
            ax.plot(dates, rows[col], label=label, color=color, linewidth=1.25)
        ax.axhline(0, color="grey", linewidth=.7)
        ax.set(title=f"{horizon}-month forecast", ylabel="Price change (%)")
        ax.grid(alpha=.15)
    axes[0].legend(ncol=3)
    axes[1].set_xlabel("Forecast origin (month end)")
    fig.savefig(OUT / "forecast_comparison.png", dpi=160)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
