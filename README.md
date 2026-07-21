# India's Recently Listed Companies Performance Dashboard

An interactive Mountain Path Academy Streamlit project comparing 25 prominent non-financial Indian mainboard companies listed during 2024.

## Analysis included

- Issue-price return, listing-period return and wealth creation
- Annualised return, volatility, Sharpe ratio, beta and maximum drawdown
- Revenue growth, margins, ROA, ROE, liquidity and leverage
- Market capitalisation, valuation multiples and sector comparisons
- Price normalisation, rolling returns, drawdowns, correlation and risk-return mapping
- Educational composite ranking and downloadable Excel analysis
- Editable IPO universe through CSV upload

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Important

The 25-company universe is a curated educational sample, not a definitive investment ranking. Listing dates and issue prices should be checked against exchange filings before investment use. Market and financial-statement data are fetched from Yahoo Finance and can be delayed or unavailable.

Reference sources: [NSE recent listings](https://www.nseindia.com/market-data/new-stock-exchange-listings-recent) and [NSE IPO tracker](https://www.nseindia.com/ipo-tracker?type=gain_listing_date).
