import streamlit as st
import pandas as pd
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce
from datetime import datetime, timedelta

# --- 1. UI SETUP & CONFIGURATION ---
st.set_page_config(page_title="Whale Volume Alert App", layout="wide")
st.title("🐳 Whale Volume Scanner & Quick Trader")
st.write("Monitoring unusual volume spikes via free Alpaca data feeds.")

# Sidebar for secure API credential inputs
st.sidebar.header("Alpaca API Credentials")
API_KEY = st.sidebar.text_input("Alpaca API Key", type="password")
SECRET_KEY = st.sidebar.text_input("Alpaca Secret Key", type="password")

# Main input for tracking a target asset
ticker = st.text_input("Enter Stock Ticker to Scan (e.g., AAPL, NVDA, TSLA):", "AAPL").upper()

# --- 2. CORE APPLICATION LOGIC ---
if API_KEY and SECRET_KEY:
    try:
        # Initialize the Alpaca Data and Trading Clients
        data_client = StockHistoricalDataClient(API_KEY, SECRET_KEY)
        trading_client = TradingClient(API_KEY, SECRET_KEY, paper=True)
        
        # Pull minute-by-minute data for the past hour
        start_time = datetime.now() - timedelta(minutes=60)
        
        request_params = StockBarsRequest(
            symbol_or_symbols=ticker,
            timeframe=TimeFrame.Minute,
            start=start_time
        )
        
        bars = data_client.get_stock_bars(request_params)
        df = bars.df
        
        if not df.empty:
            # Clean up index format for processing
            df = df.reset_index(level=0, drop=True)
            
            # Extract current state vs historical average
            current_bar = df.iloc[-1]
            previous_bars = df.iloc[:-1]
            average_volume = previous_bars['volume'].mean()
            
            st.subheader(f"📊 Latest Activity for {ticker}")
            col1, col2, col3 = st.columns(3)
            col1.metric("Current Minute Volume", f"{int(current_bar['volume']):,}")
            col2.metric("Average Minute Volume", f"{int(average_volume):,}")
            col3.metric("Last Price", f"${current_bar['close']:.2f}")
            
            # Alert Logic: Trigger alert if current volume is 3x the recent average
            if current_bar['volume'] > (average_volume * 3):
                st.error(f"🚨 WHALE ALERT: Unusual volume spike detected on {ticker}! Volume is over 3x higher than average.")
            else:
                st.success(f"✅ Volume levels normal for {ticker}.")
                
            # --- 3. ONE-CLICK TRADING INTERFACE ---
            st.write("---")
            st.subheader("⚡ Quick Trade Execution")
            shares_to_buy = st.number_input("Number of shares to buy:", min_value=1, value=10)
            
            if st.button(f"🚀 PLACE MARKET ORDER FOR {shares_to_buy} SHARES OF {ticker}"):
                market_order_data = MarketOrderRequest(
                    symbol=ticker,
                    qty=shares_to_buy,
                    side=OrderSide.BUY,
                    time_in_force=TimeInForce.DAY
                )
                order = trading_client.submit_order(order_data=market_order_data)
                st.balloons()
                st.success(f"Order successfully submitted to Paper Account! ID: {order.id}")
                
        else:
            st.warning("No trading data returned for this ticker. Ensure the US markets are currently open.")
            
    except Exception as e:
        st.error(f"Error connecting to Alpaca: {e}")
else:
    st.info("Please enter your Alpaca API Keys in the left sidebar to initialize the real-time scanner.")
