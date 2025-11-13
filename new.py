import streamlit as st
import yfinance as yf
from datetime import date
from streamlit_tags import st_tags
import json
from pathlib import Path
import pandas as pd

# --- File to store preferences ---
PREF_FILE = Path("portfolio.json")

# --- Load saved portfolio data ---
if PREF_FILE.exists():
    with open(PREF_FILE, "r") as f:
        portfolio = json.load(f)
else:
    # Default fallback structure
    portfolio = {
        "GOLDBEES.NS": {"buy_price": 0.0, "quantity": 0}
    }

# --- App Title ---
st.title("📈 Persistent Portfolio Dashboard")

# --- Sidebar Filters ---
st.sidebar.header("Date & Interval")
start_date = st.sidebar.date_input("Start Date", date(2025, 1, 1))
end_date = st.sidebar.date_input("End Date", date(2025, 11, 12))
interval = st.sidebar.selectbox("Interval", ["1d", "1wk", "1mo"], index=0)

# --- Add / Edit Tickers ---
st.write("### Your Portfolio Stocks")
st.caption("Type stock tickers (Yahoo Finance symbols). Press Enter to add or remove.")

# Extract tickers list
tickers = list(portfolio.keys())

tickers = st_tags(
    label="",
    text="Type and press Enter",
    value=tickers,
    maxtags=20,
)

# If new tickers are added, initialize them
for t in tickers:
    if t not in portfolio:
        portfolio[t] = {"buy_price": 0.0, "quantity": 0}

# If tickers removed, clean up
for t in list(portfolio.keys()):
    if t not in tickers:
        del portfolio[t]

# --- Portfolio Input Section ---
st.markdown("---")
st.write("### Enter Your Buy Details")

portfolio_data = []
for ticker in portfolio.keys():
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.markdown(f"**{ticker}**")
    with col2:
        buy_price = st.number_input(
            f"Buy Price ({ticker})", min_value=0.0, value=float(portfolio[ticker]['buy_price']),
            step=0.01, key=f"price_{ticker}"
        )
    with col3:
        quantity = st.number_input(
            f"Quantity ({ticker})", min_value=0, value=int(portfolio[ticker]['quantity']),
            step=1, key=f"qty_{ticker}"
        )

    # Update in memory
    portfolio[ticker]["buy_price"] = buy_price
    portfolio[ticker]["quantity"] = quantity

    # Get latest price
    try:
        latest_price = yf.Ticker(ticker).history(period="1d")["Close"].iloc[-1]
    except Exception:
        latest_price = 0.0

    cost = buy_price * quantity
    current_value = latest_price * quantity
    profit_loss = current_value - cost

    portfolio_data.append({
        "Ticker": ticker,
        "Buy Price": buy_price,
        "Quantity": quantity,
        "Current Price": round(latest_price, 2),
        "Total Cost": round(cost, 2),
        "Current Value": round(current_value, 2),
        "P/L": round(profit_loss, 2),
    })

# --- Save Portfolio Button ---
if st.button("💾 Save Portfolio Permanently"):
    with open(PREF_FILE, "w") as f:
        json.dump(portfolio, f, indent=4)
    st.success("✅ Portfolio saved permanently!")

# --- Display Portfolio Table ---
df = pd.DataFrame(portfolio_data)
if not df.empty:
    st.markdown("---")
    st.subheader("📊 Portfolio Summary")
    st.dataframe(df, use_container_width=True)

    # Totals
    total_cost = df["Total Cost"].sum()
    total_value = df["Current Value"].sum()
    total_profit = total_value - total_cost
    profit_percent = (total_profit / total_cost * 100) if total_cost > 0 else 0

    # --- Display key metrics ---
    col1, col2, col3 = st.columns(3)
    col1.metric("💸 Total Invested", f"{total_cost:,.2f}")
    col2.metric("💰 Current Value", f"{total_value:,.2f}")
    col3.metric(
        "📈 Total P/L",
        f"{total_profit:,.2f}",
        delta=f"{profit_percent:.2f}%",
        delta_color="normal" if total_profit >= 0 else "inverse"
    )

# --- Charts Section ---
if tickers:
    st.markdown("---")
    st.write("### Price Charts")
    for ticker in tickers:
        try:
            data = yf.Ticker(ticker).history(start=start_date, end=end_date, interval=interval)
            if data.empty:
                continue
            st.subheader(f"📈 {ticker}")
            st.line_chart(data["Close"])
        except Exception as e:
            st.error(f"Error fetching data for {ticker}: {e}")
