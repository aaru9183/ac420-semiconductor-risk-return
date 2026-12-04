"""Daily total-return and risk calculations shared by the dashboard and notebook."""
import numpy as np
import pandas as pd

SESSIONS_PER_YEAR = 252
BENCHMARK = "SPY"
NAMES = {
    "NVDA": "NVIDIA", "AMD": "AMD", "AVGO": "Broadcom", "INTC": "Intel",
    "SPY": "S&P 500 ETF",
}


def evaluate(data, tickers, first_year, last_year):
    """Return aligned returns, growth, drawdowns and statistics for whole years."""
    prices = data.loc[:, tickers]
    returns = prices.pct_change(fill_method=None).loc[str(first_year):str(last_year)]
    excess = returns.sub(data.loc[returns.index, "RF"], axis=0)
    start_value = pd.DataFrame(100.0, index=[prices.index[prices.index.get_loc(returns.index[0]) - 1]],
                               columns=tickers)
    growth = pd.concat([start_value, 100 * (1 + returns).cumprod()])
    drawdown = growth.div(growth.cummax()).sub(1)

    volatility = returns.std(ddof=1) * np.sqrt(SESSIONS_PER_YEAR)
    market = excess[BENCHMARK]
    summary = pd.DataFrame({
        "Ending value": growth.iloc[-1],
        "Total return": growth.iloc[-1].div(100).sub(1),
        "Annualized return": growth.iloc[-1].div(100).pow(SESSIONS_PER_YEAR / len(returns)).sub(1),
        "Annualized volatility": volatility,
        "Sharpe": excess.mean().div(excess.std(ddof=1)) * np.sqrt(SESSIONS_PER_YEAR),
        "Max drawdown": drawdown.min(),
        "Beta vs. SPY": excess.apply(lambda asset: asset.cov(market) / market.var(ddof=1)),
    })
    return returns, growth, drawdown, summary


def annual_returns(returns):
    return (1 + returns).groupby(returns.index.year).prod().sub(1).rename_axis("Year")
