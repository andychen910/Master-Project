# Presentation notes

## 1. Title

This project asks how interest-rate changes are associated with later U.S. house-price growth and whether the pattern differs across seven states. The results are preliminary and associational.

## 2. Research question and design

The national analysis uses monthly observations and distributed lags to examine timing. The state analysis uses quarterly FHFA HPI growth and fixed effects. We are not claiming a causal monetary-policy effect because the design does not isolate exogenous policy shocks.

## 3. Data and sample

The national HPI starts in January 1987. The monthly file contains 469 months through January 2026, while model-specific missing values and lags reduce the baseline sample to 454. The quarterly panel has seven states and 1,064 usable state-quarter observations from 1988 Q1 through 2025 Q4. It starts after 1987 because the model needs prior-year controls and lagged state HPI growth.

## 4. Monthly baseline

In the baseline, the federal funds change coefficient is -0.018, with a 95 percent HAC interval from -0.676 to 0.641 and p = 0.958. This specification does not show a precise association. Replacing the rate measure with the 10-year Treasury yield produces a positive coefficient of 0.325 (95 percent interval 0.099 to 0.550, p = 0.005). This difference is a reason to describe the result as specification-sensitive rather than choosing one estimate as definitive.

## 5. Distributed lags

The 6-, 12-, 18-, and 24-month specifications have cumulative federal funds coefficients of -0.428, -0.474, -0.995, and -1.508. Every 95 percent HAC interval includes zero. Therefore, the current models do not identify a stable response timing. These models use overlapping year-over-year growth as the dependent variable, which is one reason the HAC lag choice matters.

## 6. Robustness

The post-March-2020 interaction is -1.918 (95 percent HAC interval -3.405 to -0.430, p = 0.012). This is an exploratory specification result and is not causal evidence. The month-over-month outcome also changes the estimate. Residual diagnostics reject no heteroskedasticity and no serial correlation in the baseline, so HAC standard errors are reported.

## 7. State panel

Quarter fixed effects absorb national shocks shared by states. Rate-by-state interactions then compare relative state slopes. Point estimates are negative and similar across the seven states. Cluster-robust inference with only seven state clusters is fragile; do not use its reported p-values as decisive evidence of heterogeneity.

## 8. Takeaway

The data pipeline and core specifications are reproducible, but the estimates do not yet support one stable, precise rate-to-house-price pattern. The right conclusion is uncertainty and sensitivity to model choices. A causal interpretation would require an identification strategy beyond these regressions.

## Likely questions

- Why use year-over-year national HPI growth? It matches the proposal and reduces seasonal noise, though it creates overlapping outcomes.
- Why does the estimation period start in 1988? The growth measure and lagged controls need prior observations even though the raw HPI starts in 1987.
- Why include quarter fixed effects in the state model? They absorb common national shocks; the interaction terms estimate relative slopes across states.
- What is the main limitation? Observational interest-rate changes are endogenous, and the state panel has only seven clusters.
- What would improve the next version? Committee feedback on a smaller preferred specification set, stronger policy-shock identification if feasible, and inference methods designed for few clusters.
