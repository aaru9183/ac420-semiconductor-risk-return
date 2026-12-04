# Semiconductor Stock Risk & Return

Boston University Questrom · AC420 Introduction to Financial Analytics · Fall 2026

## Research question

From 2021 through 2025, did NVIDIA, AMD, Broadcom or Intel deliver better risk-adjusted returns than the S&P 500?

**NVIDIA and Broadcom beat SPY on Sharpe.** AMD beat SPY on total return but trailed on Sharpe. Intel trailed on both. The five-year comparison uses 1,255 daily returns, split- and distribution-adjusted prices, and the Ken French one-month Treasury bill return as the daily risk-free rate.

| Ticker | Ending value of $100 | Annualized return | Sharpe | Max drawdown | Beta vs. SPY |
|---|---:|---:|---:|---:|---:|
| NVDA | $1,432.59 | 70.7% | 1.22 | −66.3% | 2.13 |
| AVGO | $878.66 | 54.7% | 1.16 | −41.1% | 1.61 |
| AMD | $233.52 | 18.6% | 0.52 | −65.4% | 2.01 |
| INTC | $81.93 | −3.9% | 0.07 | −70.8% | 1.43 |
| SPY | $195.39 | 14.4% | 0.68 | −24.5% | 1.00 |

## Run the Streamlit app

Unzip the project and run these commands in its folder with Python 3.12.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The app loads the included local snapshot when available. With no snapshot, it downloads historical inputs from the source providers at startup and caches them for 24 hours. Use `python data_source.py` to recreate the snapshot. Use the year slider and ticker selector to compare periods and companies. Four analysis tabs show growth, drawdowns, a sortable and downloadable risk table, and calendar-year returns. The Guide, Sources & AI, and Source code tabs document the financial concepts, data, AI use, and all project Python code.

## Reproduce the analysis in Colab

Upload `AC420_Semiconductor_Analysis.ipynb` to [Google Colab](https://colab.research.google.com/), then choose **Runtime → Run all**. The notebook is self-contained and fetches the original inputs. To share the notebook for submission, save a copy in your BU Google Drive and set its permissions to match the Blackboard instructions.

## Publish and submit

1. Create a public GitHub repository from the project files, including `app.py`, `analytics.py`, `data_source.py`, `requirements.txt`, `.streamlit/config.toml`, the notebook and this README. The Git ignore file keeps the local price snapshot out of the public repository when using Git. For a browser upload, omit the `data` folder.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), connect GitHub, choose the repository and its default branch, and set `app.py` as the entry point. Check that the hosted app loads, that SPY's Sharpe displays as **0.68**, and that the filters work.
3. Submit the public GitHub URL, BU-shared Colab URL, deployed Streamlit URL and the two-minute MP4 in [AC420 Blackboard](https://learn.bu.edu/ultra/courses/_350985_1/outline). Course instructions and any permission requirements take precedence.

## Course requirements

[Lecture 23 project requirements](https://learn.bu.edu/ultra/courses/_350985_1/file/_19103091_1?courseId=_350985_1) and the [project milestones](https://learn.bu.edu/ultra/courses/_350985_1/file/_19059937_1?courseId=_350985_1) list the December 4 deadline at 11:00 p.m. ET, the four Blackboard submission items, and the presentation format. Use the accompanying six slides for the four-minute introduction and the presentation notes for the live demo and Q&A. The original proposal was a separate milestone.

## Data and conventions

- [Yahoo Finance historical prices](https://finance.yahoo.com/quote/SPY/history/) supply adjusted closes for NVDA, AMD, AVGO, INTC and SPY. December 31, 2020 is the baseline for the first 2021 return.
- [Ken French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors.html) supplies the daily risk-free series. The reported percentages are converted to decimal returns.
- [SPY fund information](https://www.ssga.com/us/en/institutional/etfs/state-street-spdr-sp-500-etf-trust-spy) describes the benchmark vehicle. The ETF's observed returns are used.
- Sharpe uses the mean and sample standard deviation of daily excess returns, annualized with √252. Beta is the regression slope with an intercept using excess returns. Maximum drawdown uses the running peak including the initial $100.
- The project is descriptive. The selected stocks do not represent the full sector, the results depend on the date range, and the returns exclude investor taxes and trading costs.

## AI disclosure

OpenAI ChatGPT (Codex) assisted with the analysis design, generated the code, and drafted the project materials. The demo uses Piper synthetic narration.
