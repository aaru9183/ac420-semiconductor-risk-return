"""AC420 Streamlit dashboard for historical returns and risk."""
import json
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from analytics import BENCHMARK, NAMES, annual_returns, evaluate
from data_source import PRICE_SOURCE, RF_SOURCE, TICKERS, load_inputs

COLORS = {
    "NVDA": "#008579", "AMD": "#BD5C13", "AVGO": "#6052C5",
    "INTC": "#1469A5", "SPY": "#334155",
}
PERFORMANCE_COLUMNS = {
    "Ending value": "${:,.2f}", "Total return": "{:+.1%}",
    "Annualized return": "{:+.1%}", "Annualized volatility": "{:.1%}",
    "Sharpe": "{:.2f}", "Max drawdown": "{:.1%}", "Beta vs. SPY": "{:.2f}",
}
QUEST = (
    "From 2021 through 2025, did NVIDIA, AMD, Broadcom or Intel deliver "
    "better risk-adjusted returns than the S&P 500?"
)

st.set_page_config(page_title="Semiconductor Risk & Return", page_icon="📈", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
[data-testid="stAppViewContainer"] {font-family:"DM Sans",sans-serif;}
[data-testid="stHeader"] {background:transparent;}
[data-testid="stMainBlockContainer"] {max-width:1280px;padding:2.55rem 3rem 2rem;}
[data-testid="stSidebar"] {border-right:1px solid #D9E4EC;}
[data-testid="stSidebarContent"] {background:#EFF4F8;}
[data-testid="stSidebarUserContent"] {padding-top:2.5rem;}
[data-testid="stMetric"] {background:#fff;border:1px solid #DCE5EB;border-radius:13px;padding:0.7rem 0.95rem;}
[data-testid="stMetricLabel"] p {font-weight:700;color:#405468;}
[data-testid="stMetricValue"] {font-family:"Manrope",sans-serif;font-weight:800;}
[data-testid="stTabs"] button {font-weight:700;}
h1,h2,h3 {font-family:"Manrope",sans-serif;letter-spacing:-.035em;}
.project-header {background:linear-gradient(110deg,#12263A 5%,#194054 100%);color:#F6FBFE;border-radius:19px;padding:1.35rem 1.7rem 1.2rem;}
.project-header .context {font:700 .72rem "DM Sans",sans-serif;text-transform:uppercase;letter-spacing:.13em;color:#A2E1D3;}
.project-header h1 {color:#fff;font-size:clamp(1.7rem,4vw,2.65rem);margin:.25rem 0 .32rem;padding:0;line-height:1.1;}
.project-header p {color:#E1EDF3;margin:.5rem 0 0;font-size:1rem;}
@media(max-width:760px){[data-testid="stMainBlockContainer"]{padding:2rem 1rem 1rem;}.project-header{padding:1.2rem;}}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner="Loading historical market data…", ttl=86400)
def get_data():
    return load_inputs()


def timeseries(values, *, height=392, drawdown=False, log=False):
    fig = go.Figure()
    for ticker in values:
        fig.add_scatter(
            x=values.index, y=values[ticker], name=ticker, mode="lines",
            line={"color": COLORS[ticker], "width": 2.35,
                  "dash": "dash" if ticker == BENCHMARK else "solid"},
            hovertemplate="%{y:.1%}<extra></extra>" if drawdown else "$%{y:,.2f}<extra></extra>",
        )
    fig.update_layout(
        height=height, margin={"t": 28, "r": 16, "b": 35, "l": 28},
        paper_bgcolor="#FBFCFE", plot_bgcolor="#FBFCFE", hovermode="x unified",
        font={"family": "DM Sans, Arial", "color": "#33475A", "size": 12},
        legend={"orientation": "h", "y": 1.10, "x": 0, "font": {"size": 12}},
        xaxis={"showgrid": False, "fixedrange": True, "hoverformat": "%b %d, %Y"},
        yaxis={
            "gridcolor": "#DFE7EF", "zerolinecolor": "#C9D7E3", "fixedrange": True,
            "type": "log" if log else "linear",
            **({"tickformat": ".0%"} if drawdown else {"tickprefix": "$", "tickformat": ",.0f"}),
        },
    )
    return fig


def view_label(ticker):
    return f"{ticker} · {NAMES[ticker]}"


with st.sidebar:
    st.header("Comparison")
    first_year, last_year = st.slider("Calendar years", 2021, 2025, (2021, 2025))
    selected = st.multiselect("Semiconductor stocks", TICKERS[:-1],
                              default=TICKERS[:-1], format_func=view_label)
    st.caption("SPY stays visible as the S&P 500 benchmark.")
    st.divider()
    st.markdown("**Data sources**")
    st.markdown("[Yahoo Finance · adjusted prices](" + PRICE_SOURCE.format(ticker="SPY") + ")")
    st.markdown("[Ken French Data Library · daily T-bill returns](" + RF_SOURCE + ")")

st.markdown(f"""
<div class="project-header">
  <div class="context">Boston University · AC420 Financial Analytics</div>
  <h1>Semiconductor Risk &amp; Return</h1>
  <p>{QUEST}</p>
</div>
""", unsafe_allow_html=True)

try:
    data = get_data()
except (OSError, ValueError, RuntimeError) as exc:
    st.error(f"The historical data could not be loaded. {exc}")
    st.stop()

tickers = [ticker for ticker in TICKERS if ticker in selected or ticker == BENCHMARK]
returns, growth, drawdown, summary = evaluate(data, tickers, first_year, last_year)
ranked = summary.sort_values("Sharpe", ascending=False)
leader = ranked.index[0]
benchmark_sharpe = summary.at[BENCHMARK, "Sharpe"]
outperformers = [
    ticker for ticker in ranked.index if ticker != BENCHMARK and
    summary.at[ticker, "Sharpe"] > benchmark_sharpe
]
period = str(first_year) if first_year == last_year else f"{first_year}–{last_year}"
st.caption(f"{period}   ·   {len(returns):,} trading sessions   ·   USD total-return estimates")
winners = ", ".join(outperformers)
cards = st.columns(3)
cards[0].metric("Highest Sharpe ratio", f"{leader}  {ranked.iloc[0]['Sharpe']:.2f}")
cards[1].metric("SPY Sharpe ratio", f"{benchmark_sharpe:.2f}")
cards[2].metric("Stocks above SPY on Sharpe", f"{len(outperformers)} of {len(selected)}",
                help=winners if winners else "No selected stock beat SPY on Sharpe in this window.")

benchmark_label = f"SPY ({benchmark_sharpe:.2f})"
if outperformers:
    labels = [f"{NAMES[ticker]} ({summary.at[ticker, 'Sharpe']:.2f})"
              for ticker in outperformers]
    names = labels[0] if len(labels) == 1 else ", ".join(labels[:-1]) + f" and {labels[-1]}"
    takeaway = f"{names} beat {benchmark_label} on Sharpe."
    if len(outperformers) >= 2:
        first, second = outperformers[:2]
        first_loss = -summary.at[first, "Max drawdown"]
        second_loss = -summary.at[second, "Max drawdown"]
        takeaway += (f" {NAMES[second]}'s worst drawdown was {second_loss:.1%}, "
                     f"compared with {first_loss:.1%} for {NAMES[first]}.")
elif selected:
    takeaway = f"{benchmark_label} matched or exceeded every selected stock on Sharpe."
else:
    takeaway = f"{benchmark_label} is the benchmark. Select a stock to compare its Sharpe ratio."

if selected and (ranked["Sharpe"] < 0).all():
    takeaway += " Every displayed Sharpe ratio was negative."

st.info(f"**{period} takeaway.** {takeaway}")

growth_tab, draw_tab, metrics_tab, years_tab, help_tab, sources_tab, code_tab = st.tabs(
    ["Growth of $100", "Drawdowns", "Risk metrics", "Calendar-year returns",
     "Guide", "Sources & AI", "Source code"]
)

with growth_tab:
    title, control = st.columns([4, 1], vertical_alignment="center")
    title.markdown("### Growth of $100")
    log = control.toggle("Log scale", value=False)
    st.plotly_chart(timeseries(growth, log=log), width="stretch",
                    config={"displayModeBar": False}, key="growth_chart")
    st.caption("Starting value uses the close immediately before the first selected year. "
               "Adjusted closes account for splits and cash distributions.")

with draw_tab:
    st.markdown("### Decline from the previous peak")
    st.plotly_chart(timeseries(drawdown, drawdown=True), width="stretch",
                    config={"displayModeBar": False}, key="drawdown_chart")
    st.caption("Each series starts at 0% at the baseline. It returns to 0% when it reaches a new high.")

with metrics_tab:
    st.markdown("### Performance and risk")
    st.caption("Ranked by annualized Sharpe ratio.")
    labels = {"Ending value": "Ending $100", "Annualized return": "Ann. return",
              "Annualized volatility": "Ann. volatility"}
    display = ranked.rename(columns=labels)
    display.index.name = "Ticker"
    formats = {labels.get(column, column): fmt for column, fmt in PERFORMANCE_COLUMNS.items()}
    st.dataframe(display.style.format(formats), width="stretch",
                 height=39 + (len(display) + 1) * 35)
    st.download_button("Download metrics CSV", ranked.round(8).to_csv(index_label="Ticker"),
                       file_name=f"risk_metrics_{first_year}_{last_year}.csv", mime="text/csv")

with years_tab:
    st.markdown("### Calendar-year total returns")
    by_year = annual_returns(returns)
    st.dataframe(by_year.style.format("{:+.1%}"), width="stretch",
                 height=39 + (len(by_year) + 1) * 35)
    st.caption("Calendar-year return compounds all daily returns within the year.")

with help_tab:
    st.markdown("### Using the dashboard")
    st.markdown("""
1. Set the calendar-year range in the sidebar. Both endpoint years are included.
2. Add or remove stocks. The dashed SPY benchmark stays visible.
3. Hover over a chart for values by date. Use the log scale in the Growth tab to compare proportional changes.
4. Open **Risk metrics** to rank assets by Sharpe or download the selected period as CSV.
""")
    st.markdown("### Financial concepts")
    st.markdown("""
- **Daily total return** divides today's adjusted close by the previous adjusted close and subtracts one.
- **Annualized return** raises cumulative growth to the power of 252 divided by the number of sessions, then subtracts one. **Annualized volatility** multiplies the standard deviation of daily returns by √252.
- **Sharpe ratio** divides mean daily excess return by the sample standard deviation of daily excess returns and multiplies by √252. Daily excess return subtracts the Ken French daily one-month Treasury bill return.
- **Maximum drawdown** is the lowest percentage change from a running peak, including the starting balance.
- **Beta** is the slope of the asset's daily excess returns regressed on SPY's daily excess returns with an intercept. SPY's beta is 1 by construction.
- The sample covers four selected companies and one historical window. Results can change with the time window. Returns exclude trading costs and investor taxes.
""")

with sources_tab:
    st.markdown("### Data sources")
    st.markdown("**Yahoo Finance** supplies prices adjusted for splits and distributions for each ticker.")
    st.markdown("**Historical prices**  " + " · ".join(
        f"[{ticker}]({PRICE_SOURCE.format(ticker=ticker)})" for ticker in TICKERS
    ))

    st.markdown(f"[Ken French Data Library]({RF_SOURCE}) supplies the one-month Treasury bill return used as the daily risk-free rate.")
    st.markdown("[State Street SPY fund information](https://www.ssga.com/us/en/institutional/etfs/state-street-spdr-sp-500-etf-trust-spy) describes the S&P 500 benchmark ETF.")
    st.markdown("### Implementation")
    st.markdown(
        "The project uses [Python](https://www.python.org/), [pandas](https://pandas.pydata.org/), "
        "[NumPy](https://numpy.org/), [Plotly](https://plotly.com/python/), "
        "[Streamlit](https://docs.streamlit.io/) and [Matplotlib](https://matplotlib.org/). "
        "All reported metrics are computed from the linked data."
    )
    st.markdown("### AI disclosure")
    st.markdown("OpenAI was used for the design and research.")

with code_tab:
    st.markdown("### Full Python source")
    project_dir = Path(__file__).resolve().parent
    selected_file = st.selectbox(
        "Source file", ["app.py", "analytics.py", "data_source.py", "Colab notebook"]
    )
    if selected_file == "Colab notebook":
        notebook_path = project_dir / "AC420_Semiconductor_Analysis.ipynb"
        notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
        cells = ["".join(cell["source"]) for cell in notebook["cells"] if cell["cell_type"] == "code"]
        st.code("\n\n".join(cells), language="python")
        st.download_button("Download Colab notebook", notebook_path.read_bytes(),
                           file_name=notebook_path.name, mime="application/x-ipynb+json")
    else:
        st.code((project_dir / selected_file).read_text(encoding="utf-8"), language="python")
