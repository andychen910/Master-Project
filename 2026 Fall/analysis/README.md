# Revised research-question analysis

From the repository root install the requirements and run:

    python3 "2026 Fall/data_prep/prepare_data.py"
    python3 "2026 Fall/data_prep/prepare_monthly.py"
    python3 "2026 Fall/analysis/research_questions.py"
    python3 "2026 Fall/analysis/create_research_presentation.py"

Export the resulting PPTX to PDF using LibreOffice or PowerPoint. The revised
presentation, speaking notes, common-sample lag results, robustness table,
relative state comparisons, joint test and diagnostics are in `output/`.
For monthly HAC estimation, each specification uses its longest contiguous
valid sample; the four lag windows use the same 24-lag eligible sample.
The state model differences each state against Arizona within each quarter,
with state intercepts and one common lagged HPI coefficient. The covariance
uses quarter-aggregated scores with a four-quarter Bartlett HAC bandwidth.
It is asymptotic in time, conditional on seven states and the model. It does
not identify the national rate main effect. See the notes for qualifications.

The older `run_analysis.py`, `create_presentation.py`, and their CSV/PNG model
outputs are historical and superseded. The original quarter fixed effects
model incorrectly displayed absolute state slopes, which are not identified.
Its scripts refuse to run as entry points. Use the revised outputs instead.

## Mortgage-rate and nationwide benchmark revision

For the latest results, run from the repository root after installing the data
preparation requirements:

    python3 "2026 Fall/data_prep/prepare_monthly.py"
    python3 "2026 Fall/analysis/estimate_mortgage.py"
    python3 "2026 Fall/analysis/forecast_home_prices.py"
    python3 "2026 Fall/analysis/state_rate_regimes.py"
    python3 "2026 Fall/analysis/compare_forecast_models.py"
    python3 "2026 Fall/analysis/present_mortgage.py"
    soffice --headless --convert-to pdf --outdir "2026 Fall/analysis/output/mortgage" "2026 Fall/analysis/output/mortgage/master_project_presentation.pptx"

The official input snapshots are in dataset/official. The previous results
above use Arizona as the reference and are retained for historical comparison.
The current deliverables are all under output/mortgage.

Mortgage averages require at least four weekly observations per month or
twelve per quarter. Rate changes and outcomes are calculated on regular
calendar grids before selecting complete observations. The quarterly sample
ends at the last full quarter covered by the monthly estimation sample.
Annual growth is 100 times the 12-month or four-quarter log price change.
The timing appendix uses 100 times the log price change from month t to month t+h. Question 2 uses the realized percentage change to score 6- and 12-month direction forecasts. Question 4 compares three algorithms on the same price inputs and forecast months. The forecast appendix reports correct drop alerts and overall direction accuracy by forecast-origin period.
Bands and intervals are pointwise. Timing comparisons regress each pairwise
difference in future growth on the same regressors and common starting months.
Bartlett HAC uses calendar-based scores and bandwidths of 12 months for
contemporaneous monthly models, 24 months for future growth, and four quarters
for states. State slopes use a separate intercept for each state and pool
scores by quarter before HAC estimation. The joint Wald test is asymptotic in
quarters and compares the seven slopes to zero. The U.S. benchmark includes
the seven states. No causal identification strategy is used.

Question 3 now uses same-quarter means by the sign of the change in the
quarterly average mortgage rate. It compares 1987 Q1 through 2025 Q4.
Quarterly HAC intervals use four lags. Q3 is a historical comparison.

The English PDF and PowerPoint are the current presentation. The Traditional Chinese deck and notes are retained as an earlier version.
