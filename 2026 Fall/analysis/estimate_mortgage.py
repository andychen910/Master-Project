"""Estimate the four mortgage and housing research questions."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import chi2
import statsmodels.api as sm
from statsmodels.stats.diagnostic import acorr_ljungbox, het_breuschpagan
from statsmodels.tsa.stattools import adfuller

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "dataset/official"
PREP = HERE.parent / "data_prep/output"
OUT = HERE / "output/mortgage"
OUT.mkdir(parents=True, exist_ok=True)
STATES = ["AZ", "CA", "FL", "IL", "NY", "OH", "TX"]
CONTROLS = ["inflation", "unemployment_change", "employment_growth", "lag_growth"]


def read_months():
    data = pd.read_csv(PREP / "national_monthly_analysis.csv", parse_dates=["date"])
    return data.set_index("date").sort_index().asfreq("MS")


def fit(data, outcome, regressors, bandwidth):
    fitted = sm.OLS(data[outcome], sm.add_constant(data[regressors], has_constant="add")).fit()
    return fitted, calendar_hac(fitted, data.index, bandwidth)


def calendar_hac(fitted, index, bandwidth):
    """Sum scores within period and use Bartlett weights at actual calendar lags."""
    periods = index.to_period("M") if isinstance(index, pd.DatetimeIndex) else index
    scores = pd.DataFrame(fitted.model.exog * np.asarray(fitted.resid)[:, None], index=periods)
    scores = scores.groupby(level=0).sum().reindex(
        pd.period_range(periods.min(), periods.max(), freq=periods.freq), fill_value=0
    ).to_numpy()
    meat = scores.T @ scores
    for lag in range(1, bandwidth + 1):
        cross = scores[lag:].T @ scores[:-lag]
        meat += (1 - lag / (bandwidth + 1)) * (cross + cross.T)
    bread = np.asarray(fitted.normalized_cov_params)
    return np.asarray(bread @ meat @ bread)


def result(data, fitted, covariance, term, label, bandwidth, unit, question):
    weights = np.zeros(len(fitted.params))
    if isinstance(term, str):
        weights[fitted.params.index.get_loc(term)] = 1
    else:
        for name, weight in term.items():
            weights[fitted.params.index.get_loc(name)] = weight
    estimate = float(weights @ fitted.params)
    error = float(np.sqrt(max(0, weights @ covariance @ weights)))
    return dict(question=question, model=label, estimate=estimate, low=estimate-1.96*error,
                high=estimate+1.96*error, n=len(data), start=str(data.index.min())[:10],
                end=str(data.index.max())[:10], hac=bandwidth, unit=unit)


def plot(rows, filename, xlabel, ylabel, horizontal=False):
    frame = pd.DataFrame(rows)
    positions = np.arange(len(frame))
    errors = [frame.estimate - frame.low, frame.high - frame.estimate]
    fig, ax = plt.subplots(figsize=(8, 4.3), layout="constrained")
    if horizontal:
        ax.errorbar(frame.estimate, positions, xerr=errors, fmt="o", capsize=4, color="#246482")
        ax.set_yticks(positions, frame.model)
        ax.invert_yaxis()
        ax.axvline(0, color="grey", lw=1)
    else:
        ax.errorbar(positions, frame.estimate, yerr=errors, fmt="o", capsize=4, color="#246482")
        ax.set_xticks(positions, frame.model)
        ax.axhline(0, color="grey", lw=1)
    ax.set(xlabel=xlabel, ylabel=ylabel)
    ax.grid(alpha=.2)
    fig.savefig(OUT / filename, dpi=170)
    plt.close(fig)


def hpi_data():
    columns = ["area", "year", "quarter", "index"]
    frames = [pd.read_csv(RAW / f"fhfa_{region}.csv", header=None, names=columns)
              for region in ["state", "us_and_census"]]
    data = pd.concat(frames, ignore_index=True)
    data = data[data.area.isin([*STATES, "USA"])].copy()
    assert all((frame["year"] * 4 + frame["quarter"]).max() ==
               (data["year"] * 4 + data["quarter"]).max() for frame in frames)
    data["period"] = pd.PeriodIndex.from_fields(year=data.year, quarter=data.quarter, freq="Q")
    index = data.pivot(index="period", columns="area", values="index").sort_index()
    assert (index > 0).all().all()
    return index.reindex(pd.period_range(index.index.min(), index.index.max(), freq="Q"))


def main():
    mortgage = pd.read_csv(RAW / "mortgage30us.csv", parse_dates=["observation_date"])
    weekly = mortgage.set_index("observation_date").MORTGAGE30US.sort_index()
    assert weekly.index.is_unique and weekly.notna().all()
    data = read_months()
    monthly_rate = weekly.resample("MS")
    data["mortgage"] = monthly_rate.mean().where(monthly_rate.count() >= 4)
    log_price = 100 * np.log(data.CSUSHPINSA)
    data["annual"] = log_price.diff(12)
    data["monthly"] = log_price.diff()
    data["lag_growth"] = data.annual.shift()
    data["lag_monthly"] = data.monthly.shift()
    data["inflation"] = 100 * np.log(data.CPIAUCSL).diff(12)
    data["employment_growth"] = 100 * np.log(data.PAYEMS).diff(12)
    data["unemployment_change"] = data.UNRATE.diff()
    rate_columns = {"Funds rate": "funds_change", "10-year yield": "treasury_change",
                    "Mortgage rate": "mortgage_change"}
    data[list(rate_columns.values())] = data[["FEDFUNDS", "GS10", "mortgage"]].diff()
    data["spread_change"] = data.mortgage_change - data.treasury_change
    annual_unit = "YoY log percentage points per rate percentage point"
    base = data.dropna(subset=["annual", *CONTROLS, *rate_columns.values()])
    rows = []
    for label, rate in rate_columns.items():
        model, cov = fit(base, "annual", [rate, *CONTROLS], 12)
        rows.append(result(base, model, cov, rate, label, 12, annual_unit, 1))
    q1 = rows.copy()

    horizons = [6, 12, 18, 24]
    for h in horizons:
        data[f"future_{h}"] = log_price.shift(-h) - log_price
    timing = base.join(data[[f"future_{h}" for h in horizons]]).dropna()
    timing_rows = []
    contrasts = []
    for h in horizons:
        model, cov = fit(timing, f"future_{h}", ["mortgage_change", *CONTROLS], 24)
        timing_rows.append(result(timing, model, cov, "mortgage_change", str(h), 24,
                                  "Cumulative log percentage points per rate percentage point", 2))
        for earlier in [k for k in horizons if k < h]:
            comparison = timing.assign(difference=timing[f"future_{h}"] - timing[f"future_{earlier}"])
            model, cov = fit(comparison, "difference", ["mortgage_change", *CONTROLS], 24)
            contrasts.append(result(comparison, model, cov, "mortgage_change",
                                    f"{h} vs {earlier}", 24, timing_rows[-1]["unit"], 2))
    rows.extend(timing_rows)
    pd.DataFrame(contrasts).to_csv(OUT / "timing_contrasts.csv", index=False)

    hpi = hpi_data()
    growth = 100 * np.log(hpi).diff(4)
    quarter_rate = weekly.groupby(weekly.index.to_period("Q"))
    rate = quarter_rate.mean().where(quarter_rate.count() >= 12).diff().rename("rate_change")
    quarter_end = base.index.max().to_period("Q")
    if base.index.max().month % 3:
        quarter_end -= 1
    gaps = growth[STATES].sub(growth.USA, axis=0).join(rate).loc["1987Q1":quarter_end].dropna()
    stacked = gaps[STATES].stack().rename("gap").reset_index()
    stacked.columns = ["quarter", "state", "gap"]
    stacked = stacked.join(gaps.rate_change, on="quarter").set_index("quarter")
    intercepts, slopes = [], []
    for state in STATES:
        indicator = stacked.state.eq(state).astype(float)
        stacked[f"Intercept {state}"] = indicator
        stacked[state] = indicator * stacked.rate_change
        intercepts.append(f"Intercept {state}")
        slopes.append(state)
    state_model = sm.OLS(stacked.gap, stacked[intercepts + slopes]).fit()
    cov = calendar_hac(state_model, stacked.index, 4)
    state_rows = [result(gaps, state_model, cov, state, state, 4,
                         "State minus U.S. YoY growth, log pp per rate pp", 3) for state in STATES]
    rows.extend(state_rows)
    slope_cov = cov[-len(STATES):, -len(STATES):]
    coefficients = state_model.params[slopes].to_numpy()
    assert np.linalg.matrix_rank(slope_cov) == len(STATES)
    statistic = float(coefficients @ np.linalg.solve(slope_cov, coefficients))
    p_value = float(chi2.sf(statistic, len(STATES)))

    monthly_controls = [*CONTROLS[:-1], "lag_monthly"]
    matched = base.dropna(subset=["monthly", "lag_monthly"])
    month_dummies = pd.get_dummies(matched.index.month, prefix="month", drop_first=True, dtype=float)
    month_dummies.index = matched.index
    seasonal = matched.join(month_dummies)
    robustness = [
        (base, "annual", ["mortgage_change", *CONTROLS], "Full sample", "mortgage_change", annual_unit),
        (base.loc[:"2020-02-01"], "annual", ["mortgage_change", *CONTROLS], "Before March 2020", "mortgage_change", annual_unit),
        (matched, "annual", ["mortgage_change", *CONTROLS], "Annual, matched months", "mortgage_change", annual_unit),
        (seasonal, "monthly", ["mortgage_change", *monthly_controls, *month_dummies.columns],
         "Monthly, seasonal controls", "mortgage_change", "MoM log percentage points per rate percentage point"),
    ]
    robust_rows = []
    for sample, outcome, regressors, name, term, unit in robustness:
        model, cov = fit(sample, outcome, regressors, 12)
        robust_rows.append(result(sample, model, cov, term, name, 12, unit, 4))
    model, cov = fit(base, "annual", ["treasury_change", "spread_change", *CONTROLS], 12)
    for label, term in [("10-year yield, holding spread fixed", "treasury_change"),
                        ("Mortgage spread, holding yield fixed", "spread_change")]:
        robust_rows.append(result(base, model, cov, term, label, 12, annual_unit, 4))
    rows.extend(robust_rows)

    model, _ = fit(base, "annual", ["mortgage_change", *CONTROLS], 12)
    blocks = base.groupby(base.index.to_period("M").asi8 - np.arange(len(base)))
    contiguous = max((part for _, part in blocks), key=len)
    diag_model, _ = fit(contiguous, "annual", ["mortgage_change", *CONTROLS], 12)
    diagnostics = dict(
        state_joint_chi2=statistic, state_joint_df=len(STATES), state_joint_p=p_value,
        baseline_omitted_months=int(len(pd.date_range(base.index.min(), base.index.max(), freq="MS")) - len(base)),
        diagnostic_block_start=str(contiguous.index.min().date()), diagnostic_block_end=str(contiguous.index.max().date()),
        adf_yoy_p=float(adfuller(contiguous.annual)[1]),
        adf_monthly_p=float(adfuller(contiguous.monthly)[1]),
        ljung_box_p=float(acorr_ljungbox(diag_model.resid, lags=[12], return_df=True).lb_pvalue.iloc[0]),
        breusch_pagan_p=float(het_breuschpagan(model.resid, model.model.exog)[1]),
        q1_months=len(base), q2_months=len(timing), q3_quarters=len(gaps),
        fhfa_release_last_quarter=str(hpi.index.max()),
    )
    pd.DataFrame(rows).to_csv(OUT / "estimates.csv", index=False)
    (OUT / "diagnostics.json").write_text(json.dumps(diagnostics, indent=2) + "\n")
    plot(q1, "national.png", "Association with annual HPI growth (log percentage points)", "", True)
    plot(timing_rows, "timing.png", "Months ahead", "Cumulative HPI growth (log percentage points)")
    plot(state_rows, "states.png", "State minus U.S. annual growth (log percentage points)", "", True)
    print(pd.DataFrame(rows).to_string(index=False))
    print(json.dumps(diagnostics, indent=2))


if __name__ == "__main__":
    main()
