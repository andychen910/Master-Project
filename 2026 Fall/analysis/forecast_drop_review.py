"""Summarize saved forecast performance by forecast-origin period."""
import matplotlib.pyplot as plt
import pandas as pd

PERIODS = ["Full backtest", "2005–2009", "2010–2019", "2020–2025"]
MODELS = ["Linear regression", "Logistic regression", "Random forest", "Linear + indicators"]


def review_forecasts(out):
    folder = out / "forecast"
    algorithms = pd.read_csv(folder / "algorithm_predictions.csv")
    original = pd.read_csv(folder / "predictions.csv")
    extra = original.assign(model=MODELS[-1], actual_up=original.actual.gt(0),
                            predicted_up=original.prices_and_indicators.gt(0))
    predictions = pd.concat([algorithms, extra[algorithms.columns]], ignore_index=True)
    assert (predictions.groupby(["horizon", "origin"]).model.nunique() == len(MODELS)).all()
    assert (predictions.groupby(["horizon", "origin"]).actual_up.nunique() == 1).all()
    year = predictions.origin.str[:4].astype(int)
    predictions["period"] = pd.cut(year, [2004, 2009, 2019, 2025], labels=PERIODS[1:])
    assert predictions.period.notna().all()
    result = []
    for period in PERIODS:
        sample = predictions if period == PERIODS[0] else predictions[predictions.period.eq(period)]
        for (horizon, model), rows in sample.groupby(["horizon", "model"]):
            alerts = ~rows.predicted_up
            declines = ~rows.actual_up
            hits = int((alerts & declines).sum())
            result.append(dict(horizon=horizon, period=period, model=model, n=len(rows),
                               correct=int(rows.predicted_up.eq(rows.actual_up).sum()),
                               alerts=int(alerts.sum()), correct_alerts=hits, declines=int(declines.sum())))
    summary = pd.DataFrame(result)
    summary["overall_accuracy"] = summary.correct / summary.n
    summary["alert_accuracy"] = summary.correct_alerts / summary.alerts
    summary["decline_detection"] = summary.correct_alerts / summary.declines
    summary.to_csv(folder / "drop_review.csv", index=False)
    for horizon, rows in summary.groupby("horizon"):
        plot_review(rows, out / f"forecast_drop_review_{horizon}.png")
    return summary


def plot_review(rows, path):
    indexed = rows.set_index(["model", "period"])
    fig, ax = plt.subplots(figsize=(12, 4.7))
    ax.axis("off")
    values = []
    for model in MODELS:
        line = []
        for period in PERIODS:
            row = indexed.loc[model, period]
            alert = (f"{int(row.correct_alerts)}/{int(row.alerts)} ({row.alert_accuracy:.0%})"
                     if row.alerts else "No alerts (0/0)")
            line.append(f"{alert}\n{int(row.correct)}/{int(row.n)} ({row.overall_accuracy:.0%})")
        values.append(line)
    table = ax.table(cellText=values, rowLabels=["Linear", "Logistic", "Random\nforest", "Linear +\nindicators"], colLabels=PERIODS,
                     cellLoc="center", rowLoc="left", bbox=[.19, .02, .81, .96])
    table.auto_set_font_size(False)
    table.set_fontsize(12)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor("white")
        cell.set_facecolor("#d9e8f1" if row == 0 or col == 0 else "#eff4f7")
        if row == 0 or col == -1:
            cell.set_text_props(weight="bold", color="#254666")
    fig.subplots_adjust(left=.025, right=.985, bottom=.02, top=.98)
    fig.savefig(path, dpi=160)
    plt.close(fig)
