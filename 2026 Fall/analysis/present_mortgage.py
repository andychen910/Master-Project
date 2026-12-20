"""Generate the English mortgage and housing deck and speaker notes."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pptx import Presentation
from pptx.util import Inches

from forecast_drop_review import MODELS, PERIODS, review_forecasts
from create_presentation import NAVY, WHITE, add_bullets, add_image, add_text, base_slide

OUT = Path(__file__).resolve().parent / "output/mortgage"
estimates = pd.read_csv(OUT / "estimates.csv")
diag = json.loads((OUT / "diagnostics.json").read_text())
tables = {q: estimates[estimates.question == q].set_index("model") for q in range(1, 5)}
title = ("How Do U.S. Housing Prices Respond to Interest-Rate Changes, "
         "and How Does the Response Differ Across States?")


def estimate(question, model):
    row = tables[question].loc[model]
    return f"{row.estimate:+.2f} (95% CI {row.low:+.2f} to {row.high:+.2f})"


def sample(question):
    row = tables[question].iloc[0]
    width = 6 if question == 3 else 7
    return f"{row.start[:width]} to {row.end[:width]}, {row.n} " + ("quarters" if question == 3 else "months")


def comparison_chart(question, filename, axis_label):
    rows = tables[question].copy()
    if question == 3:
        rows = rows.sort_values("estimate", ascending=False)
    fig, ax = plt.subplots(figsize=(8.4, 4.5), layout="constrained")
    for y, (label, row) in enumerate(rows.iterrows()):
        color = "#18786f" if question == 2 and row.high < 0 else "#315878"
        ax.errorbar(row.estimate, y, xerr=[[row.estimate - row.low], [row.high - row.estimate]],
                    fmt="o", color=color, capsize=4, markersize=7)
    ax.axvline(0, color="#697887", linestyle="--", linewidth=1)
    labels = [f"{name} months" if question == 2 else name for name in rows.index]
    ax.set_yticks(range(len(labels)), labels, fontsize=12)
    ax.invert_yaxis()
    ax.set_xlabel(axis_label, fontsize=11)
    ax.set_title("Estimate and individual 95% confidence interval", fontsize=13, loc="left")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", alpha=.18)
    fig.savefig(OUT / filename, dpi=180)
    plt.close(fig)


def forecast_chart(scores):
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.4), layout="constrained")
    models = [
        ("prices_only", "Past prices", "#2c527b"),
        ("prices_and_indicators", "Prices + indicators", "#287a70"),
        ("always_up", "Always predict up", "#9ba7b3"),
    ]
    for ax, horizon in zip(axes, (6, 12)):
        values = [100 * scores.loc[(horizon, model), "direction_accuracy"] for model, _, _ in models]
        bars = ax.barh([label for _, label, _ in models], values, color=[color for _, _, color in models])
        ax.bar_label(bars, labels=[f"{value:.1f}%" for value in values], padding=4)
        ax.invert_yaxis()
        ax.set(xlim=(0, 104), xlabel="Correct up/down predictions (%)", title=f"{horizon} months ahead")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", alpha=.15)
        ax.set_axisbelow(True)
    fig.savefig(OUT / "forecast_direction.png", dpi=180)
    plt.close(fig)


def state_regime_chart(results):
    fig, ax = plt.subplots(figsize=(8.4, 4.5), layout="constrained")
    groups = [("Rising", -.15, "#a45035"), ("Falling", .15, "#315878")]
    for group, offset, color in groups:
        rows = results[results.group.eq(group)].reset_index(drop=True)
        ax.errorbar(rows["mean"], rows.index + offset,
                    xerr=[rows["mean"] - rows.low, rows.high - rows["mean"]],
                    fmt="o", color=color, capsize=3, label=f"{group} mortgage rate")
    ax.set_yticks(rows.index, rows.state)
    ax.invert_yaxis()
    ax.axvline(0, color="#697887", linestyle="--", linewidth=1)
    ax.set_xlabel("Mean state minus U.S. annual HPI growth (log percentage points)")
    ax.set_title("Historical averages and individual 95% confidence intervals", loc="left")
    ax.legend(loc="lower right")
    ax.grid(axis="x", alpha=.18)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(OUT / "state_rate_regimes.png", dpi=180)
    plt.close(fig)


def algorithm_chart(algorithms, scores):
    fig, axes = plt.subplots(3, 2, figsize=(9, 5.5), layout="constrained", sharex=True)
    for column, horizon in enumerate((6, 12)):
        rows = algorithms.xs(horizon)
        baseline = scores.loc[(horizon, "prices_only")]
        categories = [
            ("direction_accuracy", "Overall", int(baseline.n)),
            ("up_accuracy", "Actual increases", int(baseline.up_months)),
            ("down_accuracy", "Actual declines", int(baseline.down_months)),
        ]
        for row, (metric, label, count) in enumerate(categories):
            ax = axes[row, column]
            values = 100 * rows[metric]
            bars = ax.barh(rows.index, values, color=["#315878", "#287a70", "#a45035"])
            labels = [f"{round(value * count / 100)}/{count} ({value:.1f}%)" for value in values]
            ax.bar_label(bars, labels=labels, padding=3, fontsize=9)
            ax.invert_yaxis()
            ax.set(xlim=(0, 133), xticks=range(0, 101, 25), title=f"{horizon} months | {label}")
            ax.set_axisbelow(True)
            ax.grid(axis="x", alpha=.18)
            ax.spines[["top", "right", "left"]].set_visible(False)
            ax.tick_params(axis="y", length=0)
            if row == 2:
                ax.set_xlabel("Correct predictions (%)")
    fig.savefig(OUT / "forecast_models.png", dpi=180)
    plt.close(fig)


def main():
    scores = pd.read_csv(OUT / "forecast/summary.csv").set_index(["horizon", "model"])
    forecast_chart(scores)
    algorithms = pd.read_csv(OUT / "forecast/algorithm_summary.csv").set_index(["horizon", "model"])
    algorithm_chart(algorithms, scores)
    drop_review = review_forecasts(OUT)
    winners = {h: algorithms.xs(h).direction_accuracy.idxmax() for h in (6, 12)}
    down_winners = {h: algorithms.xs(h).down_accuracy.idxmax() for h in (6, 12)}
    errors = {}
    for horizon in (6, 12):
        baseline = scores.loc[(horizon, "prices_only")]
        expanded = scores.loc[(horizon, "prices_and_indicators")]
        errors[horizon] = f"{baseline.mae:.2f} vs. {expanded.mae:.2f}"
    comparison_chart(2, "timing.png", "Future cumulative U.S. HPI growth (log percentage points)")
    regimes = pd.read_csv(OUT / "state_rate_regimes.csv")
    state_regime_chart(regimes)
    sample_info = regimes.iloc[0]
    az = regimes[regimes.state.eq("AZ")].set_index("group")["mean"]
    differences = regimes[regimes.group.eq("Rising minus falling")]
    includes_zero = int(((differences.low <= 0) & (differences.high >= 0)).sum())
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.33), Inches(7.5)
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY
    add_text(slide, .85, 1.45, 11.65, 2.65, title, 36, WHITE, True)
    add_text(slide, .85, 5.05, 11.65, .65, "Andy Chen | Master's Project | December 2026", 20, WHITE)

    slide = base_slide(deck, "Data and comparison design", "Study design")
    add_bullets(slide, [
        "Monthly U.S. results use Case-Shiller HPI, FRED-MD controls and Freddie Mac mortgage rates.",
        "Quarterly state comparisons use one FHFA All-Transactions release for the U.S. and all seven states.",
        "Association models use log growth. The forecast compares actual percentage changes in the national index.",
        "Intervals account for serial correlation. State inference also allows correlation across states within a quarter.",
    ], size=21)

    questions = [
        (1, "How do the three rates compare?", "national.png",
         f"Funds-rate estimate is close to zero. The 10-year yield and mortgage-rate estimates are positive for same-month year-over-year HPI growth.\n\nMortgage rate {estimate(1, 'Mortgage rate')}."),
        (2, "Do indicators improve 6- and 12-month forecasts?", "forecast_direction.png",
         "Both models use linear regression. Using past prices alone gave higher accuracy at both horizons.\n\n"
         "When prices actually rose or fell, this model got the direction right:\n"
         f"6 months: {scores.loc[(6, 'prices_only'), 'up_accuracy']:.0%} up, {scores.loc[(6, 'prices_only'), 'down_accuracy']:.0%} down.\n"
         f"12 months: {scores.loc[(12, 'prices_only'), 'up_accuracy']:.0%} up, {scores.loc[(12, 'prices_only'), 'down_accuracy']:.0%} down."),
        (3, "How do seven states compare when mortgage rates rise or fall?", "state_rate_regimes.png",
         f"Arizona averaged {az['Rising']:+.2f} points versus the U.S. when rates rose and {az['Falling']:+.2f} when rates fell.\n\nFor {includes_zero} of seven states, the interval for the rising-versus-falling difference includes zero."),
    ]
    for question, heading, figure, takeaway in questions:
        section = "Question 2 | Comparing input data" if question == 2 else f"Question {question}"
        slide = base_slide(deck, heading, section)
        add_image(slide, OUT / figure, .68, 1.58, w=7.55)
        add_text(slide, 8.5, 1.7, 4.1, 3.95, takeaway, 19, NAVY)
        if question == 2:
            caption = "Monthly backtest since 2005 | 247 six-month forecasts and 241 twelve-month forecasts | Revised historical data"
        elif question == 3:
            caption = (f"{sample_info.start} to {sample_info.end} | {sample_info.rising_n} rising and "
                       f"{sample_info.falling_n} falling quarters | U.S. benchmark includes the seven states")
        else:
            rate = "rate"
            caption = f"{sample(question)}. Estimates per 1 percentage point increase in the {rate}."
        add_text(slide, .75, 6.36, 11.9, .44, caption, 13)

    slide = base_slide(deck, "Forecast accuracy overall, in rises and in declines", "Question 4 | Comparing models")
    add_image(slide, OUT / "forecast_models.png", .64, 1.47, w=7.8)
    takeaway = "\n".join(
        f"{h} months: {winners[h]} ({algorithms.loc[(h, winners[h]), 'direction_accuracy']:.1%})."
        for h in (6, 12)
    )
    decline = "\n".join(
        f"{h} months: {down_winners[h]} ({algorithms.loc[(h, down_winners[h]), 'down_accuracy']:.1%})."
        for h in (6, 12)
    )
    add_text(slide, 8.55, 1.62, 4.35, 4.5,
             f"Highest overall accuracy\n{takeaway}\n\nBest at identifying actual declines\n{decline}",
             17, NAVY)
    add_text(slide, .75, 6.35, 11.9, .44,
             "All three models use the same past house price data and month-of-year controls, with the same forecast months.", 13)

    robustness = [
        f"Full sample, annual growth ({tables[4].iloc[0].n} months)   {estimate(4, 'Full sample')}",
        f"Before March 2020, annual growth ({tables[4].iloc[1].n} months)   {estimate(4, 'Before March 2020')}",
        f"Monthly growth with seasonal controls, same 454 months   {estimate(4, 'Monthly, seasonal controls')}",
        f"10-year yield, holding mortgage spread fixed   {estimate(4, '10-year yield, holding spread fixed')}",
        f"Mortgage spread, holding 10-year yield fixed   {estimate(4, 'Mortgage spread, holding yield fixed')}",
    ]
    slide = base_slide(deck, "What the results support", "Interpretation")
    add_bullets(slide, [
        "The contemporaneous association varies by rate measure.",
        "Past prices alone predicted the direction better at 6 and 12 months in this backtest.",
        "State gaps vary across rising and falling rate quarters, with uncertainty about each difference.",
        "Drop alert reliability varies by period. See the appendix for correct alerts and total alerts.",
        f"The annual growth ADF test (p = {diag['adf_yoy_p']:.3f}) did not reject a unit root. Residual diagnostics flag serial correlation and unequal variance. Interpret the estimates as observational associations.",
    ], size=19)

    slide = base_slide(deck, "Mortgage rates and future price growth", "Appendix | Timing estimates")
    add_image(slide, OUT / "timing.png", .68, 1.58, w=7.55)
    add_text(slide, 8.5, 1.7, 4.1, 3.95,
             "The 12- and 24-month estimates are negative and their individual intervals exclude zero. Direct comparisons do not establish which horizon has the strongest association.",
             19, NAVY)
    add_text(slide, .75, 6.36, 11.9, .44,
             f"{sample(2)}. Estimates per 1 percentage point increase in the mortgage rate.", 13)
    slide = base_slide(deck, "Do the conclusions hold under alternatives?", "Appendix | Robustness")
    add_bullets(slide, robustness, size=17, y=1.52, h=4.45)
    add_text(slide, .82, 5.98, 11.73, .72,
             "The sign stays positive in the period and growth checks. The spread estimate remains imprecise. Monthly and annual estimates are on different scales.", 17, NAVY)

    for horizon in (6, 12):
        slide = base_slide(deck, f"How reliable are {horizon}-month drop alerts?", "Appendix | Question 4")
        add_text(slide, .75, 1.34, 11.8, .48,
                 "Top line: actual drops / predicted drops. Bottom line: correct directions / all forecasts.", 16)
        add_image(slide, OUT / f"forecast_drop_review_{horizon}.png", .6, 1.84, w=11.95)
        recent = drop_review[(drop_review.horizon.eq(horizon)) & drop_review.period.eq(PERIODS[-1])]
        recent_note = (
            "2020–2025: logistic regression and random forest issued no 6-month drop alerts."
            if horizon == 6 else
            f"2020–2025: all four models missed the only actual decline among {int(recent.n.iloc[0])} forecasts."
        )
        add_text(slide, .75, 6.52, 11.8, .50, recent_note + " Periods use forecast origin.", 13)
    deck.save(OUT / "master_project_presentation.pptx")

    notes = [
        f"# {title}",
        "## 1–2. Opening and design",
        "I use monthly data to estimate national associations and test forecasts, and quarterly FHFA data to compare seven states with the national benchmark.",
        "## 3. National comparison",
        f"The models use {sample(1)}. Funds rate {estimate(1, 'Funds rate')}, Treasury yield {estimate(1, '10-year yield')}, and mortgage rate {estimate(1, 'Mortgage rate')}. The dependent variable is year-over-year growth ending in the same month as the rate change.",
        "## 4. Question 2: Comparing input data",
        "Both models use linear regression, so this question tests whether adding economic indicators improves forecasts. Both use past house prices and the same calendar controls. The expanded model also uses mortgage rate levels and changes, unemployment, inflation and payroll growth. Each monthly forecast is fitted on earlier observations using the same available training rows for both models.",
        *[
            f"- {h} months: direction accuracy "
            f"{scores.loc[(h, 'prices_only'), 'direction_accuracy']:.1%} for past prices, "
            f"{scores.loc[(h, 'prices_and_indicators'), 'direction_accuracy']:.1%} with indicators, and "
            f"{scores.loc[(h, 'always_up'), 'direction_accuracy']:.1%} for always predicting up. "
            f"Mean absolute error: {errors[h]} percentage points for the two fitted models."
            for h in (6, 12)
        ],
        f"At six months, the price-only model correctly classified {scores.loc[(6, 'prices_only'), 'up_accuracy']:.1%} "
        f"of actual increases. At twelve months, it correctly classified {scores.loc[(12, 'prices_only'), 'up_accuracy']:.1%}. "
        f"Past prices alone correctly classified {scores.loc[(6, 'prices_only'), 'down_accuracy']:.1%} "
        f"of actual declines at six months and {scores.loc[(12, 'prices_only'), 'down_accuracy']:.1%} at twelve months. "
        "The expanded model had a slightly lower six-month RMSE (3.61 versus 3.63), a measure that gives larger errors more weight. "
        "The exercise uses revised historical data with assumed release lags.",
        "## 5. Seven states versus the U.S.",
        f"The sample covers {sample_info.start} to {sample_info.end}, with {sample_info.rising_n} rising, "
        f"{sample_info.falling_n} falling, and {sample_info.flat_n} flat quarters. "
        "Compare each quarterly average mortgage rate with the prior quarter. Within each group, "
        "average the state's annual HPI growth minus national annual HPI growth. The U.S. index includes all seven states. "
        f"Arizona averaged {az['Rising']:+.2f} points when rates rose and {az['Falling']:+.2f} when rates fell. "
        f"All {includes_zero} individual intervals for the rising-minus-falling contrasts include zero. "
        "Intervals use quarterly HAC with four lags. The chart compares outcomes and rates in the same quarter. "
        "A forecasting extension would use data available at each quarter end to predict the next quarter's "
        "state-minus-U.S. growth and compare accuracy with a model using past HPI alone.",
        "## 6. Question 4: Comparing models",
        "This question tests whether changing the model improves forecasts. Linear regression, logistic regression and random forest all use the same past house price data and calendar controls. Linear regression predicts a numeric price change and classifies its sign. Logistic regression and random forest classify direction directly. Models refit at each forecast origin and compare accuracy on the same months. Model settings are fixed, so these results describe the tested specifications.",
        *[
            f"- {h} months, {label}: {round(row.direction_accuracy * row.n)}/{int(row.n)} "
            f"overall ({row.direction_accuracy:.1%}), "
            f"{round(row.up_accuracy * scores.loc[(h, 'prices_only'), 'up_months'])}/{int(scores.loc[(h, 'prices_only'), 'up_months'])} "
            f"when prices rose ({row.up_accuracy:.1%}), and "
            f"{round(row.down_accuracy * scores.loc[(h, 'prices_only'), 'down_months'])}/{int(scores.loc[(h, 'prices_only'), 'down_months'])} "
            f"when prices fell ({row.down_accuracy:.1%}). Accuracy was {row.balanced_accuracy:.1%} "
            "with equal weight on up and down."
            for (h, label), row in algorithms.iterrows()
        ],
        "## 7. Limitations",
        f"An ADF test did not reject a unit root for annual growth (p = {diag['adf_yoy_p']:.3f}). The monthly growth test rejected at 5% (p = {diag['adf_monthly_p']:.3f}). The baseline residuals show serial correlation and unequal variance. HAC handles uncertainty under serial dependence, but does not resolve nonstationarity or isolate unexpected interest-rate changes.",
        "## 8. Appendix: timing estimates",
        f"The four models use {sample(2)} as their common starting months. They measure log growth from the starting month to each horizon. The negative 12- and 24-month estimates describe future growth, which differs from the same-month year-over-year measure on the prior slide. The intervals are pointwise and the six between-horizon intervals include zero. At 6 and 18 months the individual intervals include zero. At 12 and 24 months they exclude zero. The six direct comparisons answer a separate question: whether estimates at different horizons can be distinguished. They provide insufficient evidence to rank the horizons.",
        "## 9. Appendix: Robustness",
        *[f"- {line}" for line in robustness],
        "The period comparison holds the specification fixed. The monthly and annual models use the same months and use their respective lagged growth measures. Their magnitudes are not directly comparable. The yield and spread enter together in the final model.",
    ]
    for page, horizon in enumerate((6, 12), start=10):
        notes.extend([
            f"## {page}. Appendix: {horizon}-month drop alerts by period",
            "Read the first line as: of the times the model forecast a drop, how many actually fell? "
            "Read the second line as: of all forecasts, how many got the direction right? "
            "The comparison includes the three price-only methods from Question 4 and the expanded linear model from Question 2. "
            "Periods refer to forecast origins, so the realized outcome can fall in the next period. "
            "The last period ends at the final evaluable forecast origin. The forecast windows overlap, and "
            "a high percentage based on a few alerts provides limited evidence.",
        ])
        subset = drop_review[drop_review.horizon.eq(horizon)].set_index(["model", "period"])
        for period in PERIODS:
            for model in MODELS:
                row = subset.loc[model, period]
                accuracy = f"{row.alert_accuracy:.1%}" if row.alerts else "undefined"
                notes.append(f"- {period}, {model}: {int(row.correct_alerts)}/{int(row.alerts)} "
                             f"drop alerts were correct ({accuracy}). Overall, {int(row.correct)}/{int(row.n)} "
                             f"directions were correct ({row.overall_accuracy:.1%}).")
    (OUT / "presentation_notes.md").write_text("\n\n".join(notes) + "\n")


if __name__ == "__main__":
    main()
