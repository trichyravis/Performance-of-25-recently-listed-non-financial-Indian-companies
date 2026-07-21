
from __future__ import annotations

import io
import math
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="India Recent IPO Performance | Mountain Path", page_icon="🚀", layout="wide")

NAVY, NAVY2, GOLD, GOLD2 = "#071A2F", "#0B3B67", "#D4A017", "#F3C84B"
LIGHT, TEXT, MUTED, GREEN, RED = "#F4F8FC", "#071A2F", "#61758A", "#138A5B", "#C73E47"
PALETTE = ["#0B3B67", "#D4A017", "#1F77B4", "#2CA58D", "#F28E2B", "#7A5195", "#E15759", "#59A14F"]
RISK_FREE = 0.065
TRADING_DAYS = 252
BASE = Path(__file__).resolve().parent

st.markdown(f"""
<style>
.stApp {{background:linear-gradient(180deg,#F7FAFD 0%,#EAF1F7 100%);color:{TEXT}}}
[data-testid="stSidebar"] {{background:linear-gradient(180deg,{NAVY},{NAVY2})}}
[data-testid="stSidebar"] * {{color:#F5F8FC}}
[data-testid="stSidebar"] label p {{color:{GOLD2}!important;font-weight:800!important}}
.hero {{background:linear-gradient(115deg,{NAVY} 0%,{NAVY2} 72%,#146B8C 100%);padding:28px 32px;border-radius:20px;border-bottom:5px solid {GOLD};box-shadow:0 12px 30px #071A2F22;margin-bottom:18px}}
.hero h1 {{color:white!important;margin:0;font-size:2.2rem}} .hero p {{color:#DCE9F5;font-size:1.05rem;margin:8px 0 0}}
.eyebrow {{color:{GOLD2};font-weight:900;letter-spacing:1.2px;text-transform:uppercase;font-size:.78rem}}
.section-title {{font-size:1.35rem;font-weight:900;color:{NAVY};border-left:5px solid {GOLD};padding-left:10px;margin:8px 0 14px}}
[data-testid="stMetric"] {{background:white;border:1px solid #D8E3ED;border-top:4px solid {GOLD};padding:14px;border-radius:14px;box-shadow:0 4px 12px #071A2F12}}
.stTabs [data-baseweb="tab-list"] {{gap:7px;flex-wrap:wrap;background:transparent}}
.stTabs button[data-baseweb="tab"] {{background:{NAVY2};border:2px solid {GOLD};border-radius:10px;padding:9px 13px;height:auto}}
.stTabs button[data-baseweb="tab"] p {{color:{GOLD2}!important;font-weight:900!important}}
.stTabs button[data-baseweb="tab"][aria-selected="true"] {{background:{GOLD}!important;box-shadow:0 0 0 3px #D4A01735}}
.stTabs button[data-baseweb="tab"][aria-selected="true"] p {{color:{NAVY}!important}}
.note {{background:#FFF7D6;border-left:5px solid {GOLD};padding:13px 15px;border-radius:8px;color:{NAVY};margin:12px 0}}
.profile {{background:#FFFFFF10;border:1px solid #FFFFFF30;border-radius:14px;padding:14px;margin-top:12px;text-align:center}}
.profile .name {{color:{GOLD2};font-weight:900;font-size:1.05rem;margin:0}} .profile a {{color:white!important;text-decoration:none}}
div[data-testid="stSelectbox"] [data-baseweb="select"]>div,div[data-testid="stMultiSelect"] [data-baseweb="select"]>div {{background:white!important;border:2px solid {GOLD}!important}}
div[data-testid="stSelectbox"] [data-baseweb="select"] *,div[data-testid="stMultiSelect"] input {{color:{NAVY}!important;-webkit-text-fill-color:{NAVY}!important}}
section[data-testid="stSidebar"] div[data-testid="stNumberInput"] input {{background:white!important;color:{NAVY}!important;-webkit-text-fill-color:{NAVY}!important;font-weight:800}}
section[data-testid="stSidebar"] div[data-testid="stButton"] button {{background:{GOLD}!important;color:{NAVY}!important;border:none;font-weight:900}}
.stTabs [data-baseweb="tab-list"] {{gap:10px!important;flex-wrap:wrap!important;background:#D7E1EC!important;padding:10px!important;border:1px solid #B8C8D8!important;border-radius:14px!important;box-shadow:0 4px 14px rgba(11,37,69,.12)!important}}
.stTabs button[data-baseweb="tab"] {{flex:1 1 175px!important;min-width:160px!important;min-height:52px!important;justify-content:center!important;white-space:normal!important;text-align:center!important;background:#0B2545!important;border:2px solid #F3C84B!important;border-radius:10px!important;padding:9px 13px!important;color:#F3C84B!important;box-shadow:0 3px 8px rgba(11,37,69,.22)!important;transition:all .15s ease!important}}
.stTabs button[data-baseweb="tab"] p {{color:#F3C84B!important;-webkit-text-fill-color:#F3C84B!important;font-size:.92rem!important;line-height:1.18!important;font-weight:850!important}}
.stTabs button[data-baseweb="tab"]:hover {{background:#164E7A!important;border-color:#FFF1AC!important;transform:translateY(-1px)!important}}
.stTabs button[data-baseweb="tab"][aria-selected="true"] {{background:linear-gradient(135deg,#F3C84B,#D4A017)!important;border-color:#A97908!important;box-shadow:0 4px 12px rgba(169,121,8,.35)!important}}
.stTabs button[data-baseweb="tab"][aria-selected="true"] p {{color:#071A2F!important;-webkit-text-fill-color:#071A2F!important;font-weight:900!important}}
.stTabs [data-baseweb="tab-highlight"] {{display:none!important}}
.stButton button,.stDownloadButton button {{background:#0B3B67!important;color:white!important;border:1px solid #0B3B67!important;border-radius:9px!important;font-weight:750!important}}
.stButton button:hover,.stDownloadButton button:hover {{background:#D4A017!important;color:#071A2F!important;border-color:#D4A017!important}}
section[data-testid="stSidebar"] div[data-testid="stButton"] button {{background:linear-gradient(135deg,#F3C84B,#D4A017)!important;color:#071A2F!important;-webkit-text-fill-color:#071A2F!important;border:2px solid #F9DC79!important;min-height:46px!important;border-radius:11px!important;font-weight:850!important;box-shadow:0 5px 14px rgba(0,0,0,.22)!important}}
section[data-testid="stSidebar"] div[data-testid="stButton"] button p {{color:#071A2F!important;-webkit-text-fill-color:#071A2F!important;font-weight:850!important}}
[data-baseweb="popover"] [role="listbox"] {{background:#FFF!important;border:2px solid #0B3B67!important}}
[data-baseweb="popover"] [role="option"] {{color:#0B2545!important;-webkit-text-fill-color:#0B2545!important;background:#FFF!important}}
[data-baseweb="popover"] [role="option"]:hover,[data-baseweb="popover"] [aria-selected="true"] {{background:#0B3B67!important;color:#FFF!important;-webkit-text-fill-color:#FFF!important}}
section[data-testid="stSidebar"] div[data-testid="stSelectbox"] [data-baseweb="select"] > div,section[data-testid="stSidebar"] div[data-testid="stSelectbox"] [data-baseweb="select"] > div * {{color:#071A2F!important;-webkit-text-fill-color:#071A2F!important;font-weight:800!important;opacity:1!important}}
section[data-testid="stSidebar"] div[data-testid="stSelectbox"] input,section[data-testid="stSidebar"] div[data-testid="stSelectbox"] input::placeholder,section[data-testid="stSidebar"] div[data-testid="stSelectbox"] p {{color:#071A2F!important;-webkit-text-fill-color:#071A2F!important;caret-color:#071A2F!important;font-weight:800!important;opacity:1!important}}
.selected-company-confirmation {{margin:-4px 0 10px;padding:7px 10px;background:#F3C84B;border:1px solid #D4A017;border-radius:8px;color:#071A2F!important;-webkit-text-fill-color:#071A2F!important;font-size:.84rem;font-weight:800}}
section[data-testid="stSidebar"] div[data-testid="stNumberInput"]>div {{background:#FFF!important;border:2px solid #F3C84B!important;border-radius:10px!important;overflow:hidden}}
section[data-testid="stSidebar"] div[data-testid="stNumberInput"] button {{background:#E8EEF5!important;color:#0B2545!important;border-color:#CBD8E5!important}}
section[data-testid="stSidebar"] div[data-testid="stNumberInput"] button svg {{fill:#0B2545!important;color:#0B2545!important;opacity:1!important}}
section[data-testid="stSidebar"] div[data-testid="stMultiSelect"] [data-baseweb="select"]>div {{background:#FFF!important;border:2px solid #F3C84B!important;border-radius:10px!important}}
section[data-testid="stSidebar"] div[data-testid="stMultiSelect"] [data-baseweb="tag"] {{background:#D4A017!important}}
section[data-testid="stSidebar"] div[data-testid="stMultiSelect"] [data-baseweb="tag"] span {{color:#071A2F!important;-webkit-text-fill-color:#071A2F!important;font-weight:800!important}}
section[data-testid="stSidebar"] div[data-testid="stMultiSelect"] [data-baseweb="tag"] svg {{fill:#071A2F!important;color:#071A2F!important}}
/* File uploader: prevent white-on-white text inside the sidebar drop zone */
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{background:#FFF!important;border:2px solid #F3C84B!important;border-radius:11px!important}}
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button {{background:#0B3B67!important;border:1px solid #0B3B67!important;color:#FFF!important;-webkit-text-fill-color:#FFF!important;font-weight:800!important;opacity:1!important}}
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button p,section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button span {{color:#FFF!important;-webkit-text-fill-color:#FFF!important;font-weight:800!important;opacity:1!important}}
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] small,section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] > div > div > span {{color:#38556F!important;-webkit-text-fill-color:#38556F!important;font-weight:650!important;opacity:1!important}}
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] svg {{color:#0B3B67!important;fill:#0B3B67!important;opacity:1!important}}
.uploadedFile {{background:#FFF!important;color:#071A2F!important;border:1px solid #F3C84B!important}}
.profile-card {{background:linear-gradient(135deg,#071A2F,#123B65);border:1px solid rgba(243,200,75,.42);border-radius:14px;padding:17px;margin:15px 0 8px;box-shadow:0 7px 20px rgba(0,0,0,.18)}}
.profile-card .name {{color:#F3C84B!important;font-weight:850;font-size:1rem;margin:0 0 5px}} .profile-card .title {{color:#D7E9FA!important;font-size:.81rem;line-height:1.4;margin:0 0 8px}} .profile-card .stats {{color:#AFC7DE!important;font-size:.76rem;line-height:1.45;margin:4px 0}}
.profile-card .links {{margin-top:11px;display:flex;gap:11px;flex-wrap:wrap}} .profile-card .links a {{color:#F3C84B!important;text-decoration:none;font-size:.78rem;font-weight:750}}
.about-section {{background:linear-gradient(125deg,#0B2545,#123F69);color:#EAF3FC;border:1px solid rgba(212,160,23,.45);border-radius:17px;padding:26px 30px;margin:24px 0 12px;box-shadow:0 10px 27px rgba(11,37,69,.16)}}
.about-section h3 {{color:#F3C84B!important;margin:0 0 11px}} .about-section p {{color:#EAF3FC;line-height:1.62;margin:7px 0}} .about-section .highlight {{color:#F3C84B;font-weight:800}}
.academy-link {{display:inline-block;margin-top:13px;padding:8px 16px;background:#D4A017;color:#071A2F!important;border-radius:8px;text-decoration:none;font-weight:850}}
.mp-footer {{text-align:center;padding:23px 0 8px;margin-top:25px;border-top:1px solid rgba(212,160,23,.4);color:#64778B;font-size:.84rem}}
.mp-footer .footer-brand {{color:#0B2545;font-size:1.12rem;font-weight:850}} .mp-footer .footer-profile {{color:#38556F;margin:5px 0 8px}} .mp-footer a {{color:#0B4F86;text-decoration:none;font-weight:750;margin:0 7px}}
</style>
""", unsafe_allow_html=True)


def safe_div(a, b):
    return a / b.replace(0, np.nan) if isinstance(b, pd.Series) else (np.nan if not b else a / b)


def first_row(df: pd.DataFrame, names: list[str]) -> pd.Series:
    if df.empty:
        return pd.Series(dtype=float)
    for name in names:
        if name in df.index:
            return pd.to_numeric(df.loc[name], errors="coerce")
    return pd.Series(index=df.columns, dtype=float)


def pct(v):
    return "—" if pd.isna(v) else f"{v:.1%}"


def money(v):
    return "—" if pd.isna(v) else f"₹{v:,.2f}"


def chart_layout(fig, height=480):
    fig.update_layout(
        height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white",
        font=dict(color=TEXT), margin=dict(l=25, r=20, t=60, b=35),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        hoverlabel=dict(bgcolor="white", font_color=TEXT),
    )
    fig.update_xaxes(showgrid=False, linecolor="#C9D8E5")
    fig.update_yaxes(gridcolor="#DFE8F0", zerolinecolor="#9FB4C6")
    return fig


@st.cache_data(ttl=3600, show_spinner=False)
def download_prices(tickers: tuple[str, ...], start: str, end: str):
    raw = yf.download(list(tickers), start=start, end=end, auto_adjust=True, progress=False, threads=True)
    if raw.empty:
        return pd.DataFrame(), pd.DataFrame()
    close = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else raw[["Close"]]
    volume = raw["Volume"] if isinstance(raw.columns, pd.MultiIndex) else raw[["Volume"]]
    if isinstance(close, pd.Series): close = close.to_frame(tickers[0])
    if isinstance(volume, pd.Series): volume = volume.to_frame(tickers[0])
    return close.dropna(how="all"), volume.dropna(how="all")


@st.cache_data(ttl=21600, show_spinner=False)
def company_data(ticker: str):
    t = yf.Ticker(ticker)
    try: info = t.info or {}
    except Exception: info = {}
    try: inc = t.financials.copy()
    except Exception: inc = pd.DataFrame()
    try: bal = t.balance_sheet.copy()
    except Exception: bal = pd.DataFrame()
    try: cf = t.cashflow.copy()
    except Exception: cf = pd.DataFrame()
    return info, inc, bal, cf


def annual_financials(inc, bal, cf):
    cols = sorted(set(inc.columns) | set(bal.columns) | set(cf.columns))
    out = pd.DataFrame(index=cols)
    out["Revenue"] = first_row(inc, ["Total Revenue", "Operating Revenue"])
    out["EBITDA"] = first_row(inc, ["EBITDA", "Normalized EBITDA"])
    out["EBIT"] = first_row(inc, ["EBIT", "Operating Income"])
    out["Net Income"] = first_row(inc, ["Net Income", "Net Income Common Stockholders"])
    out["Total Assets"] = first_row(bal, ["Total Assets"])
    out["Equity"] = first_row(bal, ["Stockholders Equity", "Total Equity Gross Minority Interest"])
    out["Debt"] = first_row(bal, ["Total Debt"])
    out["Cash"] = first_row(bal, ["Cash Cash Equivalents And Short Term Investments", "Cash And Cash Equivalents"])
    out["Current Assets"] = first_row(bal, ["Current Assets", "Total Current Assets"])
    out["Current Liabilities"] = first_row(bal, ["Current Liabilities", "Total Current Liabilities"])
    out["Operating Cash Flow"] = first_row(cf, ["Operating Cash Flow", "Total Cash From Operating Activities"])
    out["Capital Expenditure"] = abs(first_row(cf, ["Capital Expenditure", "Capital Expenditures"]))
    out["Free Cash Flow"] = out["Operating Cash Flow"] - out["Capital Expenditure"]
    out["Revenue Growth"] = out["Revenue"].pct_change()
    out["EBITDA Margin"] = safe_div(out["EBITDA"], out["Revenue"])
    out["Net Margin"] = safe_div(out["Net Income"], out["Revenue"])
    out["ROA"] = safe_div(out["Net Income"], out["Total Assets"].rolling(2).mean())
    out["ROE"] = safe_div(out["Net Income"], out["Equity"].rolling(2).mean())
    out["Debt / Equity"] = safe_div(out["Debt"], out["Equity"])
    out["Current Ratio"] = safe_div(out["Current Assets"], out["Current Liabilities"])
    out["Cash Conversion"] = safe_div(out["Operating Cash Flow"], out["Net Income"])
    out.index = pd.to_datetime(out.index).year
    return out.sort_index().tail(5)


def market_metrics(prices, volume, meta, benchmark=None):
    rows = []
    for ticker in prices.columns:
        s = prices[ticker].dropna()
        if len(s) < 2: continue
        r = s.pct_change().dropna(); wealth = (1 + r).cumprod(); dd = wealth / wealth.cummax() - 1
        years = max((s.index[-1] - s.index[0]).days / 365.25, 1 / 365)
        ann = (s.iloc[-1] / s.iloc[0]) ** (1 / years) - 1
        vol = r.std() * math.sqrt(TRADING_DAYS)
        beta = np.nan
        if benchmark is not None and not benchmark.empty:
            pair = pd.concat([r, benchmark.pct_change()], axis=1).dropna()
            if len(pair) > 20 and pair.iloc[:, 1].var() > 0: beta = pair.cov().iloc[0, 1] / pair.iloc[:, 1].var()
        issue = meta.loc[ticker, "Issue_Price"]
        avg_value = (volume[ticker] * prices[ticker]).dropna().tail(60).mean() if ticker in volume else np.nan
        rows.append({"Ticker":ticker, "First Traded Price":s.iloc[0], "Current Price":s.iloc[-1],
                     "Issue Price":issue, "Return vs Issue Price":s.iloc[-1]/issue-1,
                     "Return Since Data Start":s.iloc[-1]/s.iloc[0]-1, "Annualised Return":ann,
                     "Annualised Volatility":vol, "Sharpe Ratio":(ann-RISK_FREE)/vol if vol else np.nan,
                     "Maximum Drawdown":dd.min(), "Beta vs Nifty":beta,
                     "60D Avg Traded Value (₹ Cr)":avg_value/1e7})
    return pd.DataFrame(rows).set_index("Ticker")


default_meta = pd.read_csv(BASE / "ipo_universe.csv", parse_dates=["Listing_Date"])
with st.sidebar:
    st.markdown("## 🚀 IPO Analysis Controls")
    upload = st.file_uploader("Upload/replace IPO universe (CSV)", type="csv", help="Required columns: Company, Ticker, Sector, Listing_Date, Issue_Price")
    meta = pd.read_csv(upload, parse_dates=["Listing_Date"]) if upload else default_meta.copy()
    required = {"Company", "Ticker", "Sector", "Listing_Date", "Issue_Price"}
    if not required.issubset(meta.columns): st.error(f"CSV is missing: {', '.join(sorted(required-set(meta.columns)))}"); st.stop()
    sectors = st.multiselect("Sectors", sorted(meta.Sector.unique()), default=sorted(meta.Sector.unique()))
    available = meta[meta.Sector.isin(sectors)].Company.tolist()
    selected_names = st.multiselect("Companies", available, default=available)
    if not selected_names: st.warning("Select at least one company."); st.stop()
    filtered = meta[meta.Company.isin(selected_names)].copy()
    primary = st.selectbox("Detailed company", selected_names)
    st.markdown(f'<div class="selected-company-confirmation">Selected: {primary}</div>', unsafe_allow_html=True)
    investment = st.number_input("Investment per company (₹)", 10_000, 10_000_000, 100_000, 10_000)
    window = st.selectbox("Performance window", ["Since listing", "Last 1 year", "Last 6 months", "Last 3 months"], index=0)
    show_labels = st.toggle("Show chart labels", True)
    if st.button("↻ Refresh Market Data", use_container_width=True): st.cache_data.clear(); st.rerun()
    st.caption("Universe: selected prominent 2024 NSE mainboard non-financial IPOs. Data may be delayed.")
    st.markdown("""<div class='profile-card'>
    <p class='name'>Prof. V. Ravichandran</p>
    <p class='title'>Visiting Professor &amp; Professor of Practice at Leading Business Schools<br>Founder — The Mountain Path Academy</p>
    <p class='stats'>28+ years of industry experience<br>12+ years teaching Finance &amp; Financial Analytics</p>
    <div class='links'>
      <a href='https://themountainpathacademy.com' target='_blank'>🏔️ Academy</a>
      <a href='https://www.linkedin.com/in/trichyravis' target='_blank'>💼 LinkedIn</a>
      <a href='https://github.com/trichyravis' target='_blank'>💻 GitHub</a>
    </div></div>""", unsafe_allow_html=True)

meta_idx = filtered.set_index("Ticker")
ticker_to_name = filtered.set_index("Ticker").Company.to_dict()
name_to_ticker = filtered.set_index("Company").Ticker.to_dict()
primary_ticker = name_to_ticker[primary]
today = date.today() + timedelta(days=1)
window_days = {"Since listing":None, "Last 1 year":365, "Last 6 months":183, "Last 3 months":92}
earliest = filtered.Listing_Date.min().date() - timedelta(days=7)
start = earliest if window_days[window] is None else today - timedelta(days=window_days[window])

st.markdown(f"""<div class='hero'><div class='eyebrow'>The Mountain Path Academy · IPO Analytics</div><h1>India's Recently Listed Companies Performance Dashboard</h1><p>Market performance, risk, fundamentals, valuation and wealth creation across {len(filtered)} prominent non-financial IPOs.</p></div>""", unsafe_allow_html=True)

try:
    prices, volumes = download_prices(tuple(filtered.Ticker), start.isoformat(), today.isoformat())
except Exception as e:
    st.error(f"Market data could not be downloaded: {e}"); st.stop()
prices = prices.rename(columns=ticker_to_name)
volumes = volumes.rename(columns=ticker_to_name)
# Yahoo may preserve a requested ticker as an all-NaN column when no history is
# returned. Remove such columns before any first-observation calculation.
requested_companies = set(filtered.Company)
prices = prices.dropna(axis=1, how="all")
prices = prices.loc[:, ~prices.columns.duplicated()]
valid_companies = [c for c in filtered.Company if c in prices.columns and prices[c].notna().sum() >= 2]
skipped_companies = sorted(requested_companies - set(valid_companies))
filtered = filtered[filtered.Company.isin(valid_companies)].copy()
prices = prices.reindex(columns=valid_companies)
volumes = volumes.reindex(index=prices.index, columns=valid_companies)
if prices.empty or filtered.empty:
    st.error("No valid market data was returned. Refresh the data or verify the NSE tickers in the IPO universe.")
    st.stop()
if skipped_companies:
    st.warning("Market data was unavailable for: " + ", ".join(skipped_companies) + ". These companies were skipped for this session.")
if primary not in prices.columns:
    primary = prices.columns[0]; primary_ticker = name_to_ticker[primary]

try:
    nifty = yf.download("^NSEI", start=start.isoformat(), end=today.isoformat(), auto_adjust=True, progress=False)["Close"]
    if isinstance(nifty, pd.DataFrame): nifty = nifty.iloc[:,0]
except Exception: nifty = pd.Series(dtype=float)

metric_meta = filtered.copy(); metric_meta["Ticker"] = metric_meta.Company
metric_meta = metric_meta.set_index("Ticker")
mm = market_metrics(prices, volumes, metric_meta, nifty)
infos, fin = {}, {}
with st.spinner("Loading company fundamentals…"):
    for _, row in filtered.iterrows():
        info, inc, bal, cf = company_data(row.Ticker); infos[row.Company] = info; fin[row.Company] = annual_financials(inc, bal, cf)

snap = []
for n in filtered.Company:
    info=infos[n]; f=fin[n]; last=f.iloc[-1] if not f.empty else pd.Series(dtype=float)
    snap.append({"Company":n,"Sector":filtered.set_index("Company").loc[n,"Sector"],
                 "Market Cap (₹ Cr)":info.get("marketCap",np.nan)/1e7,"Revenue (₹ Cr)":last.get("Revenue",np.nan)/1e7,
                 "Revenue Growth":info.get("revenueGrowth",last.get("Revenue Growth",np.nan)),"EBITDA Margin":info.get("ebitdaMargins",last.get("EBITDA Margin",np.nan)),
                 "Net Margin":info.get("profitMargins",last.get("Net Margin",np.nan)),"ROE":info.get("returnOnEquity",last.get("ROE",np.nan)),
                 "Debt/Equity":last.get("Debt / Equity",np.nan),"Current Ratio":info.get("currentRatio",last.get("Current Ratio",np.nan)),
                 "P/E":info.get("trailingPE",np.nan),"P/B":info.get("priceToBook",np.nan),"EV/EBITDA":info.get("enterpriseToEbitda",np.nan)})
snapshot = pd.DataFrame(snap).set_index("Company")

current = mm.loc[primary]
c1,c2,c3,c4,c5,c6 = st.columns(6)
c1.metric(f"{primary} price", money(current["Current Price"]))
c2.metric("Return vs issue", pct(current["Return vs Issue Price"]))
c3.metric("Annualised return", pct(current["Annualised Return"]))
c4.metric("Volatility", pct(current["Annualised Volatility"]))
c5.metric("Sharpe ratio", "—" if pd.isna(current["Sharpe Ratio"]) else f"{current['Sharpe Ratio']:.2f}")
c6.metric("Max drawdown", pct(current["Maximum Drawdown"]))

tabs = st.tabs(["Executive Dashboard","IPO Wealth Creation","Price & Risk","Financial Performance","Ratios & Valuation","Sector Analysis","Ranking","Company Detail","Downloads & Sources","How to Navigate"])

with tabs[0]:
    st.markdown('<div class="section-title">IPO Market Scoreboard</div>', unsafe_allow_html=True)
    leaders = mm.sort_values("Return vs Issue Price", ascending=False)
    a,b,c,d = st.columns(4)
    a.metric("Companies above issue price", f"{(mm['Return vs Issue Price']>0).sum()} / {len(mm)}")
    b.metric("Median return vs issue", pct(mm["Return vs Issue Price"].median()))
    c.metric("Best performer", leaders.index[0], pct(leaders.iloc[0]["Return vs Issue Price"]))
    d.metric("Median volatility", pct(mm["Annualised Volatility"].median()))
    fig=px.bar(leaders.reset_index(),x="Ticker",y="Return vs Issue Price",color="Return vs Issue Price",color_continuous_scale=[RED,"#E9EEF3",GREEN],color_continuous_midpoint=0,title="Return from IPO Issue Price")
    fig.update_yaxes(tickformat=".0%"); fig.update_traces(text=leaders["Return vs Issue Price"].map(lambda x:f"{x:.0%}") if show_labels else None,textposition="outside"); st.plotly_chart(chart_layout(fig,540),use_container_width=True)
    display=mm.join(snapshot[["Sector","Market Cap (₹ Cr)","Revenue Growth","ROE","P/E"]])
    st.dataframe(display.style.format({"Issue Price":"₹{:,.2f}","Current Price":"₹{:,.2f}","Return vs Issue Price":"{:.1%}","Annualised Return":"{:.1%}","Annualised Volatility":"{:.1%}","Sharpe Ratio":"{:.2f}","Maximum Drawdown":"{:.1%}","Market Cap (₹ Cr)":"{:,.0f}","Revenue Growth":"{:.1%}","ROE":"{:.1%}","P/E":"{:.1f}"}),use_container_width=True)
    st.markdown('<div class="note"><b>Teaching note:</b> A strong listing or post-IPO return does not establish sustainable value creation. Compare price performance with earnings growth, cash generation, risk and valuation.</div>',unsafe_allow_html=True)

with tabs[1]:
    first_prices = prices.apply(lambda s: s.loc[s.first_valid_index()] if s.first_valid_index() is not None else np.nan)
    first_prices = first_prices.replace(0, np.nan)
    wealth=(prices/first_prices)*investment
    wealth=wealth.dropna(axis=1,how="all")
    fig=px.line(wealth,title=f"Growth of ₹{investment:,.0f} Invested at First Available Market Price",color_discrete_sequence=PALETTE)
    st.plotly_chart(chart_layout(fig,560),use_container_width=True)
    issue_wealth=pd.DataFrame(index=prices.index)
    for n in prices: issue_wealth[n]=prices[n]/metric_meta.loc[n,"Issue_Price"]*investment
    fig=px.line(issue_wealth,title=f"Value of ₹{investment:,.0f} at IPO Issue Price",color_discrete_sequence=PALETTE)
    fig.add_hline(y=investment,line_dash="dash",line_color=GOLD,annotation_text="Initial investment")
    st.plotly_chart(chart_layout(fig,560),use_container_width=True)
    outcomes=mm[["Issue Price","Current Price","Return vs Issue Price"]].copy(); outcomes["Current Value of ₹ Investment"]=investment*(1+outcomes["Return vs Issue Price"]); outcomes["Gain / Loss (₹)"]=outcomes["Current Value of ₹ Investment"]-investment
    st.dataframe(outcomes.sort_values("Gain / Loss (₹)",ascending=False).style.format({"Issue Price":"₹{:,.2f}","Current Price":"₹{:,.2f}","Return vs Issue Price":"{:.1%}","Current Value of ₹ Investment":"₹{:,.0f}","Gain / Loss (₹)":"₹{:,.0f}"}),use_container_width=True)

with tabs[2]:
    first_prices = prices.apply(lambda s: s.loc[s.first_valid_index()] if s.first_valid_index() is not None else np.nan)
    first_prices = first_prices.replace(0, np.nan)
    norm=(prices/first_prices*100).dropna(axis=1,how="all")
    st.plotly_chart(chart_layout(px.line(norm,title="Normalised Price Performance (First Available = 100)",color_discrete_sequence=PALETTE),570),use_container_width=True)
    r=prices.pct_change(); risk=mm.reset_index()
    fig=px.scatter(risk,x="Annualised Volatility",y="Annualised Return",size="60D Avg Traded Value (₹ Cr)",color="Ticker",hover_data=["Sharpe Ratio","Maximum Drawdown","Beta vs Nifty"],title="Risk–Return–Liquidity Map",color_discrete_sequence=PALETTE)
    fig.update_xaxes(tickformat=".0%"); fig.update_yaxes(tickformat=".0%"); st.plotly_chart(chart_layout(fig,540),use_container_width=True)
    dd=pd.DataFrame({n:(1+prices[n].pct_change()).cumprod()/((1+prices[n].pct_change()).cumprod()).cummax()-1 for n in prices})
    st.plotly_chart(chart_layout(px.area(dd,title="Drawdown from Previous Peak",color_discrete_sequence=PALETTE),480),use_container_width=True)
    corr=r.corr(min_periods=30); st.plotly_chart(chart_layout(px.imshow(corr,text_auto=".2f",zmin=-1,zmax=1,color_continuous_scale="RdBu_r",title="Daily Return Correlation"),700),use_container_width=True)

with tabs[3]:
    f=fin[primary]
    if f.empty: st.warning("Annual financial statements are unavailable for the selected company.")
    else:
        long=f[["Revenue","EBITDA","Net Income","Operating Cash Flow","Free Cash Flow"]].div(1e7).reset_index(names="Year").melt("Year",var_name="Metric",value_name="₹ crore")
        st.plotly_chart(chart_layout(px.bar(long,x="Year",y="₹ crore",color="Metric",barmode="group",title=f"{primary}: Reported Financial Performance",color_discrete_sequence=PALETTE),520),use_container_width=True)
        margins=f[["Revenue Growth","EBITDA Margin","Net Margin","ROA","ROE"]].reset_index(names="Year").melt("Year",var_name="Metric",value_name="Ratio")
        fig=px.line(margins,x="Year",y="Ratio",color="Metric",markers=True,title=f"{primary}: Growth, Margins and Returns",color_discrete_sequence=PALETTE); fig.update_yaxes(tickformat=".1%"); st.plotly_chart(chart_layout(fig),use_container_width=True)
    st.markdown('<div class="section-title">Latest Fundamental Peer Comparison</div>',unsafe_allow_html=True)
    metric=st.selectbox("Fundamental metric",["Market Cap (₹ Cr)","Revenue (₹ Cr)","Revenue Growth","EBITDA Margin","Net Margin","ROE"],key="fund_metric")
    comp=snapshot[[metric]].dropna().sort_values(metric,ascending=False).reset_index()
    fig=px.bar(comp,x="Company",y=metric,color="Company",title=f"Peer Comparison - {metric}",color_discrete_sequence=PALETTE)
    if metric in ["Revenue Growth","EBITDA Margin","Net Margin","ROE"]: fig.update_yaxes(tickformat=".1%")
    st.plotly_chart(chart_layout(fig,520),use_container_width=True)

with tabs[4]:
    ratios=["Revenue Growth","EBITDA Margin","Net Margin","ROE","Debt/Equity","Current Ratio","P/E","P/B","EV/EBITDA"]
    st.dataframe(snapshot[ratios].style.format({"Revenue Growth":"{:.1%}","EBITDA Margin":"{:.1%}","Net Margin":"{:.1%}","ROE":"{:.1%}","Debt/Equity":"{:.2f}","Current Ratio":"{:.2f}","P/E":"{:.1f}","P/B":"{:.1f}","EV/EBITDA":"{:.1f}"}),use_container_width=True)
    x=st.selectbox("X-axis",["Revenue Growth","ROE","EBITDA Margin","Debt/Equity"],index=0)
    y=st.selectbox("Y-axis",["P/E","P/B","EV/EBITDA","Return vs Issue Price"],index=3)
    plot=snapshot.join(mm[["Return vs Issue Price"]]).reset_index().dropna(subset=[x,y])
    fig=px.scatter(plot,x=x,y=y,size="Market Cap (₹ Cr)",color="Sector",text="Company",title=f"Fundamentals vs Valuation/Performance: {x} and {y}")
    fig.update_traces(textposition="top center");
    if x in ["Revenue Growth","ROE","EBITDA Margin"]: fig.update_xaxes(tickformat=".1%")
    if y=="Return vs Issue Price": fig.update_yaxes(tickformat=".1%")
    st.plotly_chart(chart_layout(fig,600),use_container_width=True)

with tabs[5]:
    sector=snapshot.join(mm[["Return vs Issue Price","Annualised Volatility"]]).groupby("Sector").agg(Companies=("Return vs Issue Price","size"),Median_IPO_Return=("Return vs Issue Price","median"),Median_Volatility=("Annualised Volatility","median"),Median_ROE=("ROE","median"),Median_PE=("P/E","median"),Market_Cap_Cr=("Market Cap (₹ Cr)","sum")).sort_values("Median_IPO_Return",ascending=False)
    show=sector.rename(columns={"Median_IPO_Return":"Median IPO Return","Median_Volatility":"Median Volatility","Median_ROE":"Median ROE","Median_PE":"Median P/E","Market_Cap_Cr":"Market Cap (₹ Cr)"})
    st.dataframe(show.style.format({"Median IPO Return":"{:.1%}","Median Volatility":"{:.1%}","Median ROE":"{:.1%}","Median P/E":"{:.1f}","Market Cap (₹ Cr)":"{:,.0f}"}),use_container_width=True)
    fig=px.bar(show.reset_index(),x="Sector",y="Median IPO Return",color="Median IPO Return",color_continuous_scale=[RED,"#E9EEF3",GREEN],color_continuous_midpoint=0,title="Median IPO Return by Sector"); fig.update_yaxes(tickformat=".0%"); st.plotly_chart(chart_layout(fig,520),use_container_width=True)
    fig=px.scatter(show.reset_index(),x="Median Volatility",y="Median IPO Return",size="Market Cap (₹ Cr)",text="Sector",color="Median ROE",title="Sector Risk, Return and Profitability",color_continuous_scale="Viridis"); fig.update_xaxes(tickformat=".0%");fig.update_yaxes(tickformat=".0%");fig.update_traces(textposition="top center");st.plotly_chart(chart_layout(fig,540),use_container_width=True)

with tabs[6]:
    score=pd.DataFrame(index=mm.index)
    score["IPO return score"]=mm["Return vs Issue Price"].rank(pct=True)
    score["Risk-adjusted score"]=mm["Sharpe Ratio"].rank(pct=True)
    score["Drawdown score"]=(-mm["Maximum Drawdown"]).rank(pct=True)
    score["Growth score"]=snapshot["Revenue Growth"].rank(pct=True)
    score["ROE score"]=snapshot["ROE"].rank(pct=True)
    score["Balance-sheet score"]=(-snapshot["Debt/Equity"]).rank(pct=True)
    score["Valuation score"]=(-snapshot["P/E"]).rank(pct=True)
    score["Composite / 100"]=score.mean(axis=1,skipna=True)*100
    score=score.sort_values("Composite / 100",ascending=False)
    score.index.name = "Company"
    score_chart = score.reset_index()
    fig=px.bar(score_chart,x="Company",y="Composite / 100",color="Composite / 100",color_continuous_scale=["#A7C7E7",GOLD,NAVY2],title="Educational Multi-Factor IPO Scorecard"); fig.update_xaxes(title="Company"); st.plotly_chart(chart_layout(fig,540),use_container_width=True)
    st.dataframe(score.style.format("{:.1f}"),use_container_width=True)
    st.info("Equal-weight percentile score using available observations. Missing data are skipped. This is an educational comparison, not a recommendation.")

with tabs[7]:
    info=infos[primary]; f=fin[primary]
    st.markdown(f'<div class="section-title">{primary} - Detailed Review</div>',unsafe_allow_html=True)
    a,b,c,d=st.columns(4); a.metric("Sector",filtered.set_index("Company").loc[primary,"Sector"]); b.metric("Listing date",f"{filtered.set_index('Company').loc[primary,'Listing_Date']:%d %b %Y}"); c.metric("Issue price",money(filtered.set_index("Company").loc[primary,"Issue_Price"])); d.metric("Market cap",f"₹{info.get('marketCap',np.nan)/1e7:,.0f} Cr" if info.get('marketCap') else "—")
    s=prices[primary].dropna(); fig=go.Figure(go.Scatter(x=s.index,y=s,mode="lines",line=dict(color=NAVY2,width=3),name=primary)); fig.add_hline(y=filtered.set_index("Company").loc[primary,"Issue_Price"],line_dash="dash",line_color=GOLD,annotation_text="IPO issue price"); fig.update_layout(title=f"{primary}: Market Price vs Issue Price",yaxis_title="₹");st.plotly_chart(chart_layout(fig,500),use_container_width=True)
    if not f.empty:
        statement=st.radio("Financial view",["Income & cash flow","Balance sheet","Calculated ratios"],horizontal=True)
        maps={"Income & cash flow":["Revenue","EBITDA","EBIT","Net Income","Operating Cash Flow","Capital Expenditure","Free Cash Flow"],"Balance sheet":["Total Assets","Equity","Debt","Cash","Current Assets","Current Liabilities"],"Calculated ratios":["Revenue Growth","EBITDA Margin","Net Margin","ROA","ROE","Debt / Equity","Current Ratio","Cash Conversion"]}
        st.dataframe(f[maps[statement]].T,use_container_width=True)

with tabs[8]:
    st.markdown('<div class="section-title">Download Complete Classroom Analysis</div>',unsafe_allow_html=True)
    buffer=io.BytesIO()
    with pd.ExcelWriter(buffer,engine="xlsxwriter") as writer:
        filtered.to_excel(writer,sheet_name="IPO Universe",index=False)
        prices.to_excel(writer,sheet_name="Adjusted Prices")
        mm.to_excel(writer,sheet_name="Market Metrics")
        snapshot.to_excel(writer,sheet_name="Fundamentals")
        score.to_excel(writer,sheet_name="Educational Ranking")
        for n in filtered.Company:
            fin[n].to_excel(writer,sheet_name=n[:31])
    st.download_button("⬇ Download complete IPO analysis (Excel)",buffer.getvalue(),"India_Recent_IPO_Performance_Analysis.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",use_container_width=True)
    st.download_button("⬇ Download market metrics (CSV)",mm.to_csv().encode(),"India_Recent_IPO_Market_Metrics.csv","text/csv",use_container_width=True)
    st.download_button("⬇ Download editable IPO universe (CSV)",filtered.to_csv(index=False).encode(),"IPO_Universe.csv","text/csv",use_container_width=True)
    st.markdown("""### Data and methodology
- Listing universe and issue-price metadata: curated from public IPO/exchange information; verify against final NSE/BSE offer and listing documents.
- Prices, volumes, company information and financial statements: Yahoo Finance (`yfinance`).
- Benchmark: Nifty 50 (`^NSEI`). Returns use adjusted closing prices.
- Annualised volatility assumes 252 trading days; Sharpe ratio uses a 6.5% educational risk-free assumption.
- Financial ratios depend on reported consolidated data availability and accounting classifications.
""")
    st.warning("Recently listed shares can have limited histories, low free float, high volatility and incomplete financial data. The dashboard is for education and research only—not investment advice.")

with tabs[9]:
    st.markdown('<div class="section-title">How to Navigate This Dashboard</div>', unsafe_allow_html=True)
    st.markdown("""
    This dashboard is designed for a structured review of recently listed companies. Start with the broad IPO universe, examine market performance and risk, connect the results with reported fundamentals, and only then consider valuation and ranking.

    ### 1. Set up your analysis in the sidebar

    1. **Upload/replace IPO universe (optional):** Use the default 25-company dataset or upload a CSV containing `Company`, `Ticker`, `Sector`, `Listing_Date` and `Issue_Price`.
    2. **Sectors:** Select one or more industries for focused comparison.
    3. **Companies:** Retain all companies or create a smaller peer group.
    4. **Detailed company:** Choose the company used in company-specific charts and financial statements.
    5. **Investment per company:** Enter an assumed amount for the wealth-creation simulation.
    6. **Performance window:** Analyse performance since listing or over the latest 3, 6 or 12 months.
    7. **Refresh Market Data:** Clear cached information after results announcements or when fresh prices are required.

    ### 2. Follow the recommended analytical sequence
    """)
    navigation = pd.DataFrame([
        ["1", "Executive Dashboard", "Begin with winners, laggards, median return, volatility and the overall IPO scoreboard."],
        ["2", "IPO Wealth Creation", "Compare the current value of an assumed investment from the issue price and first available traded price."],
        ["3", "Price & Risk", "Study normalised prices, volatility, Sharpe ratio, beta, drawdowns, liquidity and correlations."],
        ["4", "Financial Performance", "Connect market performance with revenue, EBITDA, profit, operating cash flow and free cash flow."],
        ["5", "Ratios & Valuation", "Review growth, margins, ROE, leverage and valuation multiples together."],
        ["6", "Sector Analysis", "Identify whether performance reflects company-specific strength or a wider sector trend."],
        ["7", "Ranking", "Use the equal-weight scorecard as a screening summary—not as a buy/sell recommendation."],
        ["8", "Company Detail", "Conduct a focused review of one company, including issue price, listing date, chart and statements."],
        ["9", "Downloads & Sources", "Download the complete Excel analysis, metrics CSV or editable IPO-universe file."],
    ], columns=["Step", "Tab", "What to do"])
    st.dataframe(navigation, hide_index=True, use_container_width=True)

    st.markdown("""
    ### 3. Interpret the key metrics correctly

    - **Return vs Issue Price:** Current market price relative to the IPO issue price. It includes post-listing performance but not dividends or transaction costs.
    - **Annualised Return:** Converts the available holding-period return into an annual rate. Interpret cautiously when the trading history is short.
    - **Annualised Volatility:** Measures variability of daily returns; higher volatility generally implies greater uncertainty.
    - **Sharpe Ratio:** Excess annualised return per unit of volatility, using the dashboard's educational risk-free-rate assumption.
    - **Maximum Drawdown:** The largest historical decline from a previous peak during the selected period.
    - **Beta vs Nifty:** Sensitivity of the company's returns to Nifty 50 movements. A short history can make beta unstable.
    - **ROE and Margins:** Indicate profitability, but should be assessed alongside leverage, cash conversion and business maturity.
    - **P/E, P/B and EV/EBITDA:** Valuation measures—not standalone signals that a company is cheap or expensive.

    ### 4. Use filters carefully

    Changing the performance window can materially alter annualised return, volatility, beta and drawdown. For fair peer comparison, use the same window and ensure that each company has sufficient trading observations. If Yahoo Finance cannot return valid data for a ticker, the app will identify and skip that company for the session.
    """)
    st.markdown('<div class="note"><b>Recommended classroom question:</b> Has post-IPO wealth creation been supported by revenue growth, profitability, cash generation and reasonable valuation—or mainly by market expectations?</div>', unsafe_allow_html=True)
    st.warning("Recently listed companies have limited price histories and may have incomplete annual financial data. Always verify listing information, corporate filings, contingent obligations and the latest consolidated results before drawing conclusions.")

st.markdown("""<div class='about-section'>
<h3>About This Project</h3>
<p>Developed by <span class='highlight'>Prof. V. Ravichandran</span>, Visiting Professor &amp; Professor of Practice at Leading Business Schools and founder of <span class='highlight'>The Mountain Path Academy</span>.</p>
<p>This classroom-ready dashboard connects IPO-market performance with financial-statement analysis, risk measurement, valuation and Python-based interactive analytics.</p>
<a class='academy-link' href='https://themountainpathacademy.com' target='_blank'>Explore The Mountain Path Academy</a>
</div>
<div class='mp-footer'>
  <div class='footer-brand'>🏔️ The Mountain Path Academy</div>
  <div class='footer-profile'>Prof. V. Ravichandran · Visiting Professor &amp; Professor of Practice at Leading Business Schools</div>
  <a href='https://themountainpathacademy.com' target='_blank'>Academy</a>
  <a href='https://www.linkedin.com/in/trichyravis' target='_blank'>LinkedIn</a>
  <a href='https://github.com/trichyravis' target='_blank'>GitHub</a><br><br>
  Learn Finance. Build Models. Analyse Markets. Create Confidence.
</div>""",unsafe_allow_html=True)
