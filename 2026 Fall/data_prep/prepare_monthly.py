#!/usr/bin/env python3
"""Prepare the proposal's national monthly analysis dataset."""

from pathlib import Path
import json
import math

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "dataset"
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(parents=True, exist_ok=True)
MACRO_FILE = DATA / "2026-02-MD.csv"
HPI_FILE = DATA / "CSUSHPINSA_MD.csv"
VARIABLES = ["FEDFUNDS", "GS10", "CPIAUCSL", "UNRATE", "PAYEMS", "HOUST"]


def transform(series, code):
    if code == 1:
        return series
    if code == 2:
        return series.diff()
    if code == 3:
        return series.diff().diff()
    if code == 4:
        return series.pow(2).diff()
    if code == 5:
        return series.where(series > 0).map(math.log).diff()
    if code == 6:
        return series.where(series > 0).map(math.log).diff().diff()
    if code == 7:
        return series.pct_change(fill_method=None)
    raise ValueError(f"Unsupported FRED-MD transformation code {code}")


def main():
    raw = pd.read_csv(MACRO_FILE, low_memory=False)
    # FRED-MD has one transform-metadata row; FRED-QD also has a factors row.
    transform_codes = raw.iloc[0].to_dict()
    macro = raw.iloc[1:].copy()
    macro["date"] = pd.to_datetime(macro["sasdate"], errors="coerce")
    macro = macro.dropna(subset=["date"]).set_index("date").sort_index()
    monthly = pd.DataFrame(index=macro.index)
    for variable in VARIABLES:
        monthly[variable] = pd.to_numeric(macro[variable], errors="coerce")
        code = int(float(transform_codes[variable]))
        monthly[f"{variable}_transformed"] = transform(monthly[variable], code)

    hpi = pd.read_csv(HPI_FILE)
    hpi["date"] = pd.to_datetime(hpi["observation_date"], errors="coerce")
    hpi["CSUSHPINSA"] = pd.to_numeric(hpi["CSUSHPINSA"], errors="coerce")
    hpi = hpi.dropna(subset=["date", "CSUSHPINSA"]).set_index("date").sort_index()
    hpi["hpi_log_growth_yoy"] = 100 * (hpi["CSUSHPINSA"].map(math.log) - hpi["CSUSHPINSA"].map(math.log).shift(12))
    hpi["hpi_log_growth_mom"] = 100 * hpi["CSUSHPINSA"].map(math.log).diff()
    monthly = monthly.join(hpi[["CSUSHPINSA", "hpi_log_growth_yoy", "hpi_log_growth_mom"]], how="inner")
    monthly.index.name = "date"
    monthly = monthly.reset_index()
    monthly["month"] = monthly["date"].dt.to_period("M").astype(str)
    analysis = monthly[monthly["date"] >= "1987-01-01"].copy()
    monthly.to_csv(OUT / "national_monthly.csv", index=False)
    analysis.to_csv(OUT / "national_monthly_analysis.csv", index=False)
    summary = {
        "fred_source": MACRO_FILE.name,
        "hpi_source": HPI_FILE.name,
        "fred_transform_codes": {v: int(float(transform_codes[v])) for v in VARIABLES},
        "monthly_rows_all": int(len(monthly)),
        "monthly_first": monthly.date.min().strftime("%Y-%m"),
        "monthly_last": monthly.date.max().strftime("%Y-%m"),
        "analysis_start": "1987-01",
        "analysis_rows": int(len(analysis)),
        "analysis_last": analysis.date.max().strftime("%Y-%m"),
        "analysis_missing_values": {k: int(v) for k, v in analysis.isna().sum().items()},
        "duplicate_months": int(analysis.duplicated("month").sum()),
        "first_available_hpi_month": hpi.index.min().strftime("%Y-%m"),
        "primary_outcome": "hpi_log_growth_yoy",
        "alternative_outcome": "hpi_log_growth_mom",
    }
    (OUT / "monthly_data_quality_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
