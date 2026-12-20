# How Do U.S. Housing Prices Respond to Interest-Rate Changes, and How Does the Response Differ Across States?

## 1–2. Opening and design

I use monthly data to estimate national associations and test forecasts, and quarterly FHFA data to compare seven states with the national benchmark.

## 3. National comparison

The models use 1988-02 to 2026-01, 454 months. Funds rate -0.02 (95% CI -0.68 to +0.64), Treasury yield +0.32 (95% CI +0.10 to +0.55), and mortgage rate +0.33 (95% CI +0.09 to +0.56). The dependent variable is year-over-year growth ending in the same month as the rate change.

## 4. Question 2: Comparing input data

Both models use linear regression, so this question tests whether adding economic indicators improves forecasts. Both use past house prices and the same calendar controls. The expanded model also uses mortgage rate levels and changes, unemployment, inflation and payroll growth. Each monthly forecast is fitted on earlier observations using the same available training rows for both models.

- 6 months: direction accuracy 78.5% for past prices, 75.3% with indicators, and 71.7% for always predicting up. Mean absolute error: 2.57 vs. 2.77 percentage points for the two fitted models.

- 12 months: direction accuracy 85.1% for past prices, 77.6% with indicators, and 73.9% for always predicting up. Mean absolute error: 5.18 vs. 5.76 percentage points for the two fitted models.

At six months, the price-only model correctly classified 88.1% of actual increases. At twelve months, it correctly classified 93.8%. Past prices alone correctly classified 54.3% of actual declines at six months and 60.3% at twelve months. The expanded model had a slightly lower six-month RMSE (3.61 versus 3.63), a measure that gives larger errors more weight. The exercise uses revised historical data with assumed release lags.

## 5. Seven states versus the U.S.

The sample covers 1987Q1 to 2025Q4, with 68 rising, 88 falling, and 0 flat quarters. Compare each quarterly average mortgage rate with the prior quarter. Within each group, average the state's annual HPI growth minus national annual HPI growth. The U.S. index includes all seven states. Arizona averaged +0.91 points when rates rose and -0.45 when rates fell. All 7 individual intervals for the rising-minus-falling contrasts include zero. Intervals use quarterly HAC with four lags. The chart compares outcomes and rates in the same quarter. A forecasting extension would use data available at each quarter end to predict the next quarter's state-minus-U.S. growth and compare accuracy with a model using past HPI alone.

## 6. Question 4: Comparing models

This question tests whether changing the model improves forecasts. Linear regression, logistic regression and random forest all use the same past house price data and calendar controls. Linear regression predicts a numeric price change and classifies its sign. Logistic regression and random forest classify direction directly. Models refit at each forecast origin and compare accuracy on the same months. Model settings are fixed, so these results describe the tested specifications.

- 6 months, Linear regression: 194/247 overall (78.5%), 156/177 when prices rose (88.1%), and 38/70 when prices fell (54.3%). Accuracy was 71.2% with equal weight on up and down.

- 6 months, Logistic regression: 202/247 overall (81.8%), 170/177 when prices rose (96.0%), and 32/70 when prices fell (45.7%). Accuracy was 70.9% with equal weight on up and down.

- 6 months, Random forest: 181/247 overall (73.3%), 159/177 when prices rose (89.8%), and 22/70 when prices fell (31.4%). Accuracy was 60.6% with equal weight on up and down.

- 12 months, Linear regression: 205/241 overall (85.1%), 167/178 when prices rose (93.8%), and 38/63 when prices fell (60.3%). Accuracy was 77.1% with equal weight on up and down.

- 12 months, Logistic regression: 193/241 overall (80.1%), 167/178 when prices rose (93.8%), and 26/63 when prices fell (41.3%). Accuracy was 67.5% with equal weight on up and down.

- 12 months, Random forest: 178/241 overall (73.9%), 165/178 when prices rose (92.7%), and 13/63 when prices fell (20.6%). Accuracy was 56.7% with equal weight on up and down.

## 7. Limitations

An ADF test did not reject a unit root for annual growth (p = 0.135). The monthly growth test rejected at 5% (p = 0.007). The baseline residuals show serial correlation and unequal variance. HAC handles uncertainty under serial dependence, but does not resolve nonstationarity or isolate unexpected interest-rate changes.

## 8. Appendix: timing estimates

The four models use 1988-02 to 2024-01, 432 months as their common starting months. They measure log growth from the starting month to each horizon. The negative 12- and 24-month estimates describe future growth, which differs from the same-month year-over-year measure on the prior slide. The intervals are pointwise and the six between-horizon intervals include zero. At 6 and 18 months the individual intervals include zero. At 12 and 24 months they exclude zero. The six direct comparisons answer a separate question: whether estimates at different horizons can be distinguished. They provide insufficient evidence to rank the horizons.

## 9. Appendix: Robustness

- Full sample, annual growth (454 months)   +0.33 (95% CI +0.09 to +0.56)

- Before March 2020, annual growth (385 months)   +0.30 (95% CI +0.07 to +0.54)

- Monthly growth with seasonal controls, same 454 months   +0.12 (95% CI +0.01 to +0.22)

- 10-year yield, holding mortgage spread fixed   +0.34 (95% CI +0.10 to +0.57)

- Mortgage spread, holding 10-year yield fixed   +0.06 (95% CI -0.34 to +0.47)

The period comparison holds the specification fixed. The monthly and annual models use the same months and use their respective lagged growth measures. Their magnitudes are not directly comparable. The yield and spread enter together in the final model.

## 10. Appendix: 6-month drop alerts by period

Read the first line as: of the times the model forecast a drop, how many actually fell? Read the second line as: of all forecasts, how many got the direction right? The comparison includes the three price-only methods from Question 4 and the expanded linear model from Question 2. Periods refer to forecast origins, so the realized outcome can fall in the next period. The last period ends at the final evaluable forecast origin. The forecast windows overlap, and a high percentage based on a few alerts provides limited evidence.

- Full backtest, Linear regression: 38/59 drop alerts were correct (64.4%). Overall, 194/247 directions were correct (78.5%).

- Full backtest, Logistic regression: 32/39 drop alerts were correct (82.1%). Overall, 202/247 directions were correct (81.8%).

- Full backtest, Random forest: 22/40 drop alerts were correct (55.0%). Overall, 181/247 directions were correct (73.3%).

- Full backtest, Linear + indicators: 37/65 drop alerts were correct (56.9%). Overall, 186/247 directions were correct (75.3%).

- 2005–2009, Linear regression: 25/29 drop alerts were correct (86.2%). Overall, 42/60 directions were correct (70.0%).

- 2005–2009, Logistic regression: 22/26 drop alerts were correct (84.6%). Overall, 39/60 directions were correct (65.0%).

- 2005–2009, Random forest: 10/15 drop alerts were correct (66.7%). Overall, 26/60 directions were correct (43.3%).

- 2005–2009, Linear + indicators: 22/26 drop alerts were correct (84.6%). Overall, 39/60 directions were correct (65.0%).

- 2010–2019, Linear regression: 12/29 drop alerts were correct (41.4%). Overall, 97/120 directions were correct (80.8%).

- 2010–2019, Logistic regression: 10/13 drop alerts were correct (76.9%). Overall, 109/120 directions were correct (90.8%).

- 2010–2019, Random forest: 12/25 drop alerts were correct (48.0%). Overall, 101/120 directions were correct (84.2%).

- 2010–2019, Linear + indicators: 14/31 drop alerts were correct (45.2%). Overall, 99/120 directions were correct (82.5%).

- 2020–2025, Linear regression: 1/1 drop alerts were correct (100.0%). Overall, 55/67 directions were correct (82.1%).

- 2020–2025, Logistic regression: 0/0 drop alerts were correct (undefined). Overall, 54/67 directions were correct (80.6%).

- 2020–2025, Random forest: 0/0 drop alerts were correct (undefined). Overall, 54/67 directions were correct (80.6%).

- 2020–2025, Linear + indicators: 1/8 drop alerts were correct (12.5%). Overall, 48/67 directions were correct (71.6%).

## 11. Appendix: 12-month drop alerts by period

Read the first line as: of the times the model forecast a drop, how many actually fell? Read the second line as: of all forecasts, how many got the direction right? The comparison includes the three price-only methods from Question 4 and the expanded linear model from Question 2. Periods refer to forecast origins, so the realized outcome can fall in the next period. The last period ends at the final evaluable forecast origin. The forecast windows overlap, and a high percentage based on a few alerts provides limited evidence.

- Full backtest, Linear regression: 38/49 drop alerts were correct (77.6%). Overall, 205/241 directions were correct (85.1%).

- Full backtest, Logistic regression: 26/37 drop alerts were correct (70.3%). Overall, 193/241 directions were correct (80.1%).

- Full backtest, Random forest: 13/26 drop alerts were correct (50.0%). Overall, 178/241 directions were correct (73.9%).

- Full backtest, Linear + indicators: 32/55 drop alerts were correct (58.2%). Overall, 187/241 directions were correct (77.6%).

- 2005–2009, Linear regression: 26/26 drop alerts were correct (100.0%). Overall, 40/60 directions were correct (66.7%).

- 2005–2009, Logistic regression: 17/17 drop alerts were correct (100.0%). Overall, 31/60 directions were correct (51.7%).

- 2005–2009, Random forest: 2/2 drop alerts were correct (100.0%). Overall, 16/60 directions were correct (26.7%).

- 2005–2009, Linear + indicators: 20/20 drop alerts were correct (100.0%). Overall, 34/60 directions were correct (56.7%).

- 2010–2019, Linear regression: 12/21 drop alerts were correct (57.1%). Overall, 107/120 directions were correct (89.2%).

- 2010–2019, Logistic regression: 9/18 drop alerts were correct (50.0%). Overall, 104/120 directions were correct (86.7%).

- 2010–2019, Random forest: 11/22 drop alerts were correct (50.0%). Overall, 104/120 directions were correct (86.7%).

- 2010–2019, Linear + indicators: 12/27 drop alerts were correct (44.4%). Overall, 101/120 directions were correct (84.2%).

- 2020–2025, Linear regression: 0/2 drop alerts were correct (0.0%). Overall, 58/61 directions were correct (95.1%).

- 2020–2025, Logistic regression: 0/2 drop alerts were correct (0.0%). Overall, 58/61 directions were correct (95.1%).

- 2020–2025, Random forest: 0/2 drop alerts were correct (0.0%). Overall, 58/61 directions were correct (95.1%).

- 2020–2025, Linear + indicators: 0/8 drop alerts were correct (0.0%). Overall, 52/61 directions were correct (85.2%).
