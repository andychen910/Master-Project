# National house price forecast backtest

Run from the repository root:

    python3 "2026 Fall/analysis/forecast_home_prices.py"

Both models predict the percent change in the national Case-Shiller index
between the forecast origin month and the month 6 or 12 months later. The
reference level at the origin is used only in the realized target, not as a
contemporaneous input. Both OLS models use trailing one-, three-, and
twelve-month HPI growth and identical calendar seasonality terms. The expanded
model adds the 30-year mortgage rate and its three-month change, the
three-month unemployment-rate change, and annual CPI and payroll growth.

Forecasts start in January 2005. Each forecast refits on earlier observations
only, with at least 120 training examples and the same usable training rows
for both models. At each month end the HPI inputs and training targets are
assumed available through three months earlier, the macro inputs through two
months earlier, and mortgage quotes through the origin month. These are
conservative availability assumptions rather than a reconstruction of exact
release dates. The source files contain revised historical values, so this is
a pseudo-real-time comparison. Forecast windows overlap, and the reported
metric differences are descriptive. A positive change counts as up.

MAE and RMSE are in percentage points. Balanced accuracy averages the hit
rates for up and non-up months. The always-up benchmark is scored on direction
only. The prices-only model had better MAE and direction accuracy at both
horizons, and better RMSE at 12 months. The expanded model had slightly lower
RMSE at six months.

## Model comparison

Run compare_forecast_models.py after forecast_home_prices.py. Question 4
holds the price and seasonal features fixed across linear regression,
standardized logistic regression (scikit-learn defaults) and a fixed random
forest (100 trees, maximum depth 4, minimum leaf size 10, seed 42).
Linear regression classifies the sign of predicted growth. The other two
models classify direction using a 0.5 probability threshold, with ties
assigned to the non-up class. The run checks that the original training
cutoffs, outcomes, row counts and price-only predictions match each origin.
The model settings were fixed for this comparison. The observed rankings
are descriptive of the tested models and sample.
