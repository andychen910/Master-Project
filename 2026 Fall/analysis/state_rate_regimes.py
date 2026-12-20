"""Compare state-minus-U.S. growth in rising and falling mortgage-rate quarters."""
import numpy as np
import pandas as pd
import statsmodels.api as sm

from estimate_mortgage import OUT, RAW, STATES, calendar_hac, hpi_data


def main():
    weekly = pd.read_csv(RAW / "mortgage30us.csv", parse_dates=["observation_date"])
    quarters = weekly.groupby(weekly.observation_date.dt.to_period("Q")).MORTGAGE30US
    change = quarters.mean().where(quarters.count() >= 12).diff().rename("change")
    growth = 100 * np.log(hpi_data()).diff(4)
    gaps = growth[STATES].sub(growth.USA, axis=0).join(change).loc["1987Q1":"2025Q4"].dropna()
    gaps = gaps.assign(rising=(gaps.change > 0).astype(float),
                       falling=(gaps.change < 0).astype(float))
    sample = gaps.loc[gaps.change.ne(0)]
    rows = []
    for state in STATES:
        model = sm.OLS(sample[state], sample[["rising", "falling"]]).fit()
        covariance = calendar_hac(model, sample.index, 4)
        for label, weights in [('Rising', [1, 0]), ('Falling', [0, 1]), ('Rising minus falling', [1, -1])]:
            weights = np.array(weights)
            mean = float(weights @ model.params)
            se = float(np.sqrt(weights @ covariance @ weights))
            rows.append(dict(state=state, group=label, mean=mean, low=mean-1.96*se,
                             high=mean+1.96*se, rising_n=int(sample.rising.sum()),
                             falling_n=int(sample.falling.sum()), flat_n=len(gaps)-len(sample),
                             start=str(gaps.index.min()), end=str(gaps.index.max())))
    results = pd.DataFrame(rows)
    results.to_csv(OUT / "state_rate_regimes.csv", index=False)
    print(results.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
