# AC420 presentation notes

## 0:00–4:00 · Introduction

- Start with the question. Which of the four chip stocks beat the S&P 500 after accounting for risk from 2021 through 2025?
- Introduce four stocks (NVIDIA, AMD, Broadcom, Intel) and the SPY benchmark. Explain why comparing final values alone can obscure volatility and large interim losses.
- Explain the sample. Daily adjusted closes, 1,255 sessions, starting from the December 31, 2020 close. Use the daily one-month Treasury bill return to measure excess returns.
- Define the decision metric in one sentence. The Sharpe ratio is the average excess return per unit of variability, annualized here from daily returns.

## 4:00–6:00 · Play the demo

Play `AC420_Streamlit_Demo.mp4`.

## 6:00–10:00 · Explain the app live

- Start with all four stocks and the 2021–2025 filter. In **Growth of $100**, compare NVIDIA's $1,432.59 with SPY's $195.39.
- Open **Risk metrics**. NVIDIA (1.22) and Broadcom (1.16) beat SPY (0.68) on Sharpe. AMD ended at $233.52 and had a Sharpe of only 0.52. Intel ended below the initial investment.
- Find the loss that accompanied NVIDIA's result. Under **Drawdowns**, show the October 2022 trough. NVIDIA lost 66.3% from its prior peak. Broadcom's worst decline over the full study was 41.1%, compared with SPY's 24.5%.
- Set both year controls to 2022 to show the period sensitivity. Broadcom had a less negative Sharpe than SPY and fell 13.3% over the calendar year versus SPY's 18.2% loss. Restore the full filter and briefly show the table download.
- End with the conclusion that NVIDIA had the highest observed Sharpe in this window. Broadcom came close with less downside and lower market sensitivity. The order depends on the dates and the risk measure.

## 10:00–12:00 · Questions

**Why use SPY?** It is a tradable S&P 500 proxy. Its adjusted close incorporates distributions.

**Why did AMD beat SPY in dollars but lose on Sharpe?** AMD's annualized volatility was 52.4%, versus SPY's 17.1%. AMD earned less excess return per unit of daily risk despite its larger compound gain.

**What does NVIDIA's 2.13 beta mean?** In the fitted daily regression, a one-percentage-point change in SPY excess return corresponds to an estimated 2.13-percentage-point move in NVIDIA excess return on average.

**Why does Intel have a slightly positive Sharpe despite losing money over the full period?** Sharpe uses average arithmetic daily excess return. Ending wealth compounds the daily returns, so large swings can produce a negative compound result even when arithmetic average excess return is slightly positive.

**Can we infer a future ranking?** The analysis compares a small, retrospectively chosen sample over one historical period. There is no out-of-sample forecast or claim of statistical significance.
