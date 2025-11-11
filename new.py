# import streamlit as st
# import yfinance as yf
# import pandas as pd
# from datetime import date

# # --- App Title ---
# st.title("📊 Stock Dashboard")

# # --- Sidebar for inputs ---
# st.sidebar.header("Customize your query")

# # Ticker input
# ticker_symbol = st.sidebar.text_input("Enter Ticker Symbol (Yahoo Finance format):", "GOLDBEES.NS")

# # Date range inputs
# start_date = st.sidebar.date_input("Start Date", date(2025, 1, 1))
# end_date = st.sidebar.date_input("End Date", date(2025, 11, 12))

# # Interval options
# interval = st.sidebar.selectbox(
#     "Select Data Interval",
#     ("1d", "1wk", "1mo"),
#     index=0
# )

# # --- Display summary ---
# st.write(f"""
# ### Showing data for: `{ticker_symbol}`
# **Date Range:** {start_date} → {end_date}  
# **Interval:** {interval}
# """)

# # --- Fetch Data ---
# try:
#     ticker_data = yf.Ticker(ticker_symbol)
#     ticker_df = ticker_data.history(start=start_date, end=end_date, interval=interval)

#     if ticker_df.empty:
#         st.warning("⚠️ No data found for this combination. Try adjusting the date range or ticker symbol.")
#     else:
#         # --- Display charts ---
#         st.subheader("📈 Closing Price")
#         st.line_chart(ticker_df["Close"])

#         st.subheader("📊 Volume Traded")
#         st.line_chart(ticker_df["Volume"])

#         # --- Optional: Show raw data ---
#         with st.expander("View Raw Data"):
#             st.dataframe(ticker_df)
# except Exception as e:
#     st.error(f"An error occurred: {e}")

import streamlit as st
import yfinance as yf
from datetime import date
from streamlit_tags import st_tags

# --- App Title ---
# st.title("📈 Multi-Stock Dashboard")

# --- Sidebar for Filters ---
# st.sidebar.header("Date & Interval")

start_date = st.sidebar.date_input("Start Date", date(2025, 1, 1))
end_date = st.sidebar.date_input("End Date", date(2025, 11, 12))
interval = st.sidebar.selectbox("Interval", ["1d", "1wk", "1mo"], index=0)

# st.write("### Add Stock Tickers")
# st.caption("Type any valid Yahoo Finance ticker symbol (e.g., AAPL, TSLA, GOLDBEES.NS, RELIANCE.NS). Press **Enter** to add multiple.")

# --- Tag input for tickers ---
tickers = st_tags(
    label="",
    text="Type and press Enter",
    value=["GOLDBEES.NS"],
    maxtags=10,
)

# --- Charts Section ---
if tickers:
    st.markdown("---")
    st.write(f"### Showing Closing Price Data for {', '.join(tickers)}")

    for ticker_symbol in tickers:
        try:
            data = yf.Ticker(ticker_symbol).history(start=start_date, end=end_date, interval=interval)
            if data.empty:
                st.warning(f"No data found for **{ticker_symbol}** — check the symbol.")
                continue

            st.subheader(f"📊 {ticker_symbol}")
            st.line_chart(data["Close"])

        except Exception as e:
            st.error(f"Error fetching data for {ticker_symbol}: {e}")
else:
    st.info("⬆️ Start by typing a ticker symbol above to see its chart.")
