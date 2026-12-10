#!/usr/bin/env python3
"""Run the proposal's core monthly and seven-state panel models."""

from pathlib import Path
import json
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.diagnostic import acorr_ljungbox, het_breuschpagan


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "2026 Fall" / "data_prep" / "output"
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(parents=True, exist_ok=True)
plt.style.use("seaborn-v0_8-whitegrid")


def fit_hac(data, formula, maxlags):
    return smf.ols(formula, data=data).fit(cov_type="HAC", cov_kwds={"maxlags": maxlags})


def record_model(name, model, data, formula, kind):
    conf = model.conf_int()
    rows = []
    for term, value in model.params.items():
        rows.append({
            "model": name, "model_type": kind, "term": term, "coefficient": value,
            "std_error": model.bse[term], "p_value": model.pvalues[term],
            "ci_95_low": conf.loc[term, 0], "ci_95_high": conf.loc[term, 1],
            "nobs": int(model.nobs), "r_squared": model.rsquared,
            "adjusted_r_squared": model.rsquared_adj, "formula": formula,
        })
    return rows


def monthly_models():
    data = pd.read_csv(DATA / "national_monthly_analysis.csv", parse_dates=["date"])
    data = data.sort_values("date").copy()
    data["hpi_lag1"] = data.hpi_log_growth_yoy.shift(1)
    data["cpi_inflation_yoy"] = 100 * (np.log(data.CPIAUCSL) - np.log(data.CPIAUCSL.shift(12)))
    data["payems_growth_yoy"] = 100 * (np.log(data.PAYEMS) - np.log(data.PAYEMS.shift(12)))
    data["fedfunds_change"] = data.FEDFUNDS.diff()
    data["unrate_change"] = data.UNRATE.diff()
    data["gs10_change"] = data.GS10.diff()
    data["post_covid"] = (data.date >= "2020-03-01").astype(int)
    core = data.dropna(subset=["hpi_log_growth_yoy", "hpi_lag1", "cpi_inflation_yoy", "unrate_change", "payems_growth_yoy", "fedfunds_change", "gs10_change"]).copy()
    results, rows, fit_objects = [], [], {}

    formulas = {
        "monthly_baseline": "hpi_log_growth_yoy ~ fedfunds_change + cpi_inflation_yoy + unrate_change + payems_growth_yoy + hpi_lag1",
        "monthly_gs10_robustness": "hpi_log_growth_yoy ~ gs10_change + cpi_inflation_yoy + unrate_change + payems_growth_yoy + hpi_lag1",
        "monthly_covid_interaction": "hpi_log_growth_yoy ~ fedfunds_change * post_covid + cpi_inflation_yoy + unrate_change + payems_growth_yoy + hpi_lag1",
        "monthly_mom_robustness": "hpi_log_growth_mom ~ fedfunds_change + cpi_inflation_yoy + unrate_change + payems_growth_yoy + hpi_log_growth_mom.shift(1)",
    }
    for name, formula in formulas.items():
        d = data.copy()
        if name == "monthly_mom_robustness":
            d["hpi_log_growth_mom.shift(1)"] = d.hpi_log_growth_mom.shift(1)
            d = d.dropna(subset=["hpi_log_growth_mom", "hpi_log_growth_mom.shift(1)", "fedfunds_change", "cpi_inflation_yoy", "unrate_change", "payems_growth_yoy"])
        else:
            d = core.copy()
        model = fit_hac(d, formula, 12)
        rows.extend(record_model(name, model, d, formula, "monthly"))
        fit_objects[name] = model
        results.append({"model": name, "formula": formula, "nobs": int(model.nobs), "r_squared": model.rsquared, "adjusted_r_squared": model.rsquared_adj, "aic": model.aic, "bic": model.bic, "covariance": "Newey-West HAC, 12 monthly lags"})

    lag_rows, lag_models = [], {}
    for window in [6, 12, 18, 24]:
        # Create calendar-month lags on the complete dated series before dropping
        # rows with missing controls, so a missing month cannot shorten a lag.
        d = data.copy()
        terms = []
        for lag in range(window + 1):
            col = f"fedfunds_change_l{lag}"
            d[col] = d.fedfunds_change.shift(lag)
            terms.append(col)
        d = d.dropna(subset=terms + ["hpi_log_growth_yoy", "cpi_inflation_yoy", "unrate_change", "payems_growth_yoy", "hpi_lag1"])
        formula = "hpi_log_growth_yoy ~ " + " + ".join(terms + ["cpi_inflation_yoy", "unrate_change", "payems_growth_yoy", "hpi_lag1"])
        model = fit_hac(d, formula, max(1, window))
        name = f"distributed_lag_{window}m"
        lag_models[name] = model
        rows.extend(record_model(name, model, d, formula, "monthly_distributed_lag"))
        cumulative = model.params[terms].sum()
        covariance = model.cov_params().loc[terms, terms].to_numpy()
        se = float(np.sqrt(np.ones(len(terms)) @ covariance @ np.ones(len(terms))))
        lag_rows.append({"model": name, "lag_window_months": window, "nobs": int(model.nobs), "r_squared": model.rsquared, "aic": model.aic, "bic": model.bic, "cumulative_rate_change_coefficient": cumulative, "cumulative_se": se, "cumulative_ci_95_low": cumulative - 1.96 * se, "cumulative_ci_95_high": cumulative + 1.96 * se, "covariance": f"Newey-West HAC, {max(1,window)} monthly lags"})

    pd.DataFrame(rows).to_csv(OUT / "monthly_model_coefficients.csv", index=False)
    pd.DataFrame(results + lag_rows).to_csv(OUT / "monthly_model_summary.csv", index=False)
    lag_coef = []
    for name, model in lag_models.items():
        for term in model.params.index:
            if term.startswith("fedfunds_change_l"):
                lo, hi = model.conf_int().loc[term]
                lag_coef.append({"model": name, "lag": int(term.rsplit("l", 1)[1]), "coefficient": model.params[term], "ci_low": lo, "ci_high": hi})
    lag_coef = pd.DataFrame(lag_coef)
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for name, group in lag_coef.groupby("model"):
        ax.plot(group.lag, group.coefficient, marker="o", linewidth=1.8, label=name.replace("distributed_lag_", ""))
        ax.fill_between(group.lag, group.ci_low, group.ci_high, alpha=.10)
    ax.axhline(0, color="black", linewidth=.8)
    ax.set(xlabel="Months after rate change", ylabel="Coefficient on federal funds rate change", title="Monthly distributed-lag estimates with 95% HAC intervals")
    ax.legend(title="Lag window", ncol=2)
    fig.tight_layout()
    fig.savefig(OUT / "monthly_distributed_lags.png", dpi=180)
    plt.close(fig)

    diagnostics = {}
    m = fit_objects["monthly_baseline"]
    design = m.model.exog
    diagnostics["monthly_baseline"] = {
        "breusch_pagan_lm_pvalue": float(het_breuschpagan(m.resid, design)[1]),
        "ljung_box_12_pvalue": float(acorr_ljungbox(m.resid, lags=[12], return_df=True)["lb_pvalue"].iloc[0]),
        "note": "Reported as residual diagnostics; HAC covariance addresses heteroskedasticity and serial correlation in inference.",
    }
    return results, lag_rows, diagnostics


def panel_models():
    panel = pd.read_csv(DATA / "state_panel_long.csv")
    panel["quarter_period"] = pd.PeriodIndex(panel.quarter, freq="Q")
    panel = panel[panel.quarter_period >= pd.Period("1987Q1", freq="Q")].sort_values(["state", "quarter_period"]).copy()
    panel["quarter_fe"] = panel.quarter_period.astype(str)
    panel["hpi_lag1"] = panel.groupby("state").hpi_log_growth.shift(1)
    macro_quarter = panel[["quarter_period", "CPIAUCSL", "PAYEMS", "FEDFUNDS", "GS10"]].drop_duplicates("quarter_period").sort_values("quarter_period")
    macro_quarter["cpi_inflation_yoy"] = 100 * (np.log(macro_quarter.CPIAUCSL) - np.log(macro_quarter.CPIAUCSL.shift(4)))
    macro_quarter["payems_growth_yoy"] = 100 * (np.log(macro_quarter.PAYEMS) - np.log(macro_quarter.PAYEMS.shift(4)))
    macro_quarter["fedfunds_change"] = macro_quarter.FEDFUNDS.diff()
    macro_quarter["gs10_change"] = macro_quarter.GS10.diff()
    panel = panel.merge(macro_quarter[["quarter_period", "cpi_inflation_yoy", "payems_growth_yoy", "fedfunds_change", "gs10_change"]], on="quarter_period", how="left", validate="many_to_one")
    panel["unrate_change"] = panel.groupby("state").UNRATE.diff()
    needed = ["hpi_log_growth", "hpi_lag1", "fedfunds_change", "cpi_inflation_yoy", "unrate_change", "payems_growth_yoy", "state"]
    panel = panel.dropna(subset=needed).copy()
    base_formula = "hpi_log_growth ~ fedfunds_change + cpi_inflation_yoy + unrate_change + payems_growth_yoy + hpi_lag1 + C(state)"
    interaction_formula = "hpi_log_growth ~ fedfunds_change * C(state) + cpi_inflation_yoy + unrate_change + payems_growth_yoy + hpi_lag1 + C(state)"
    robust_formula = "hpi_log_growth ~ gs10_change * C(state) + cpi_inflation_yoy + unrate_change + payems_growth_yoy + hpi_lag1 + C(state)"
    specs = [("state_panel_common_rate", base_formula), ("state_panel_rate_by_state", interaction_formula), ("state_panel_gs10_by_state", robust_formula)]
    coef_rows, summary = [], []
    for name, formula in specs:
        d = panel.copy()
        if name == "state_panel_gs10_by_state":
            d = d.dropna(subset=["gs10_change"])
        model = smf.ols(formula, d).fit(cov_type="cluster", cov_kwds={"groups": d["state"], "use_correction": True})
        coef_rows.extend(record_model(name, model, d, formula, "state_panel_clustered_by_state"))
        summary.append({"model": name, "formula": formula, "nobs": int(model.nobs), "states": int(d.state.nunique()), "first_quarter": str(d.quarter_period.min()), "last_quarter": str(d.quarter_period.max()), "r_squared": model.rsquared, "adjusted_r_squared": model.rsquared_adj, "aic": model.aic, "bic": model.bic, "covariance": "Clustered by state; only seven clusters, inference is fragile"})

    # Quarter fixed effects identify relative state interactions while absorbing common macro series.
    quarter_formula = "hpi_log_growth ~ fedfunds_change * C(state) + hpi_lag1 + C(state) + C(quarter_fe)"
    qmodel = smf.ols(quarter_formula, panel).fit(cov_type="cluster", cov_kwds={"groups": panel["state"], "use_correction": True})
    coef_rows.extend(record_model("state_panel_quarter_fe_interactions", qmodel, panel, quarter_formula, "state_panel_clustered_by_state"))
    summary.append({"model": "state_panel_quarter_fe_interactions", "formula": quarter_formula, "nobs": int(qmodel.nobs), "states": int(panel.state.nunique()), "first_quarter": str(panel.quarter_period.min()), "last_quarter": str(panel.quarter_period.max()), "r_squared": qmodel.rsquared, "adjusted_r_squared": qmodel.rsquared_adj, "aic": qmodel.aic, "bic": qmodel.bic, "covariance": "Clustered by state; quarter fixed effects absorb common macro main effects"})
    pd.DataFrame(coef_rows).to_csv(OUT / "panel_model_coefficients.csv", index=False)
    pd.DataFrame(summary).to_csv(OUT / "panel_model_summary.csv", index=False)
    # Report each state's total slope, including interaction relative to reference state.
    slopes = []
    for state in sorted(panel.state.unique()):
        term = f"fedfunds_change:C(state)[T.{state}]"
        # Treatment coding uses the alphabetically first state as the reference.
        base = qmodel.params.get("fedfunds_change", np.nan)
        interaction = 0.0 if state == sorted(panel.state.unique())[0] else qmodel.params.get(term, np.nan)
        slopes.append({"state": state, "rate_change_slope": base + interaction, "reference_state": sorted(panel.state.unique())[0]})
    slopes = pd.DataFrame(slopes)
    slopes.to_csv(OUT / "state_rate_slopes.csv", index=False)
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.bar(slopes.state, slopes.rate_change_slope, color="#356a8a")
    ax.axhline(0, color="black", linewidth=.8)
    ax.set(xlabel="State", ylabel="Quarterly HPI growth coefficient", title="State-specific rate-change slopes\n(quarter fixed effects; interpret with seven-cluster caution)")
    fig.tight_layout()
    fig.savefig(OUT / "state_rate_slopes.png", dpi=180)
    plt.close(fig)
    return summary, {"panel_rows": int(len(panel)), "states": sorted(panel.state.unique().tolist()), "first_quarter": str(panel.quarter_period.min()), "last_quarter": str(panel.quarter_period.max()), "warning": "Only seven states are available for cluster-robust inference; treat p-values cautiously."}


def main():
    raise RuntimeError("Legacy analysis is withdrawn: use research_questions.py; quarter fixed effects do not identify absolute rate slopes")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        monthly, lags, diagnostics = monthly_models()
        panel, panel_meta = panel_models()
    summary = {
        "monthly_models": monthly,
        "monthly_distributed_lag_models": lags,
        "monthly_diagnostics": diagnostics,
        "panel_models": panel,
        "panel_data": panel_meta,
        "interpretation": "Associational estimates; no causal identification strategy is implemented.",
        "outputs": [
            "monthly_model_summary.csv", "monthly_model_coefficients.csv", "monthly_distributed_lags.png",
            "panel_model_summary.csv", "panel_model_coefficients.csv", "state_rate_slopes.csv", "state_rate_slopes.png",
        ],
    }
    (OUT / "analysis_summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
