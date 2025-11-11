import streamlit as st
import yfinance as yf
from datetime import date
from streamlit_tags import st_tags
import json
from pathlib import Path

# --- JSON file to store preferences ---
PREF_FILE = Path("preferences.json")

# --- Load saved preferences ---
if PREF_FILE.exists():
    with open(PREF_FILE, "r") as f:
        saved_tickers = json.load(f)
else:
    saved_tickers = ["GOLDBEES.NS"]  # default if file doesn't exist

# --- App Title ---
# st.title("📈 Multi-Stock Dashboard")

# --- Sidebar for filters ---
st.sidebar.header("Date & Interval")
start_date = st.sidebar.date_input("Start Date", date(2025, 1, 1))
end_date = st.sidebar.date_input("End Date", date(2025, 11, 12))
interval = st.sidebar.selectbox("Interval", ["1d", "1wk", "1mo"], index=0)

# --- Ticker input area ---
st.write("### Add / Edit Your Preferred Tickers")
# st.caption("Type any valid Yahoo Finance symbol (e.g., AAPL, TSLA, RELIANCE.NS). Press Enter to add more.")

tickers = st_tags(
    label="",
    text="Type and press Enter",
    value=saved_tickers,
    maxtags=15,
)

# --- Save preferences permanently ---
if st.button("💾 update watchlist"):
    with open(PREF_FILE, "w") as f:
        json.dump(tickers, f)
    st.success("✅ Preferences saved permanently!")

# --- Display charts ---
if tickers:
    st.markdown("---")
    st.write(f"### Showing Closing Price Data for {', '.join(tickers)}")
    for ticker_symbol in tickers:
        try:
            data = yf.Ticker(ticker_symbol).history(start=start_date, end=end_date, interval=interval)
            if data.empty:
                st.warning(f"No data found for {ticker_symbol}")
                continue
            st.subheader(f"📊 {ticker_symbol}")
            st.line_chart(data["Close"])
        except Exception as e:
            st.error(f"Error fetching data for {ticker_symbol}: {e}")
else:
    st.info("⬆️ Add at least one ticker to view charts.")
