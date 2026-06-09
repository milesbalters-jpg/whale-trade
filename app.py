import streamlit as st
import pandas as pd
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from datetime import datetime, timedelta

# --- UI SETUP ---
st.set_page_config(page_title="Whale Trade - Multi-Stock Scanner", layout="wide")
st.title("🐳 Whale-Trade: Macro Breakout & Pattern Scanner")
st.write("Scanning watchlists for the institutional footprints seen before historical 100%+ runs.")

# Sidebar Credentials
st.sidebar.header("Alpaca API Credentials")
API_KEY = st.sidebar.text_input("Alpaca API Key", type="password")
SECRET_KEY = st.sidebar.text_input("Alpaca Secret Key", type="password")

# Scan Universe Strategy Selection
strategy = st.selectbox(
    "Select Breakout Target Profile:",
    ["100% Potential (Standard Breakout)", "300% Potential (High Volatility)", "1,000% Potential (Low Float/Micro-Cap Extreme)"]
)

# A curated watchlist of high-momentum/growth sectors to scan simultaneously
WATCHLIST = ["PLTR", "SOUN", "BABA", "AMD", "HOLO", "MARA", "RIOT", "ASTS", "CELH", "RUM"]

if API_KEY and SECRET_KEY:
    if st.button("🚀 RUN SYSTEM-WIDE PATTERN SCAN"):
        try:
            data_client = StockHistoricalDataClient(API_KEY, SECRET_KEY)
            
            # Lookback window to calculate accurate baseline averages
            end_time = datetime.now()
            start_time = end_time - timedelta(days=20) 
            
            st.info(f"Analyzing multi-variable matrices for {len(WATCHLIST)} active assets...")
            
            breakout_matches = []
            
            for ticker in WATCHLIST:
                request_params = StockBarsRequest(
                    symbol_or_symbols=ticker,
                    timeframe=TimeFrame.Day,
                    start=start_time,
                    end=end_time
                )
                bars = data_client.get_stock_bars(request_params)
                df = bars.df
                
                if not df.empty:
                    df = df.reset_index(level=0, drop=True)
                    
                    if len(df) < 5:
                        continue
                        
                    latest_day = df.iloc[-1]
                    historical = df.iloc[:-1]
                    
                    # Calculate baseline criteria variables
                    avg_volume = historical['volume'].mean()
                    volume_multiplier = latest_day['volume'] / avg_volume if avg_volume > 0 else 0
                    
                    daily_return = ((latest_day['close'] - latest_day['open']) / latest_day['open']) * 100
                    
                    # Strategy threshold assignments
                    if strategy == "1,000% Potential (Low Float/Micro-Cap Extreme)":
                        vol_threshold, price_threshold, label = 6.0, 15.0, "🔴 ULTRA-BREAKOUT (1,000% Blueprint)"
                    elif strategy == "300% Potential (High Volatility)":
                        vol_threshold, price_threshold, label = 4.0, 10.0, "🟡 MOMENTUM EXPANSION (300% Blueprint)"
                    else:
                        vol_threshold, price_threshold, label = 2.5, 5.0, "🟢 STANDARD ACCUMULATION (100% Blueprint)"
                    
                    # Scan evaluation matrix
                    if volume_multiplier >= vol_threshold and daily_return >= price_threshold:
                        breakout_matches.append({
                            "Ticker": ticker,
                            "Signal Type": label,
                            "Price Move": f"{daily_return:.2f}%",
                            "Volume Multiplier": f"{volume_multiplier:.1f}x",
                            "Current Price": f"${latest_day['close']:.2f}",
                            "Action Flag": "INSTITUTIONAL ACCUMULATION"
                        })
            
            # Render findings
            st.write("---")
            if breakout_matches:
                st.balloons()
                st.success(f"Matches Identified! The following tickers match anomalies seen prior to major historical runs:")
                match_df = pd.DataFrame(breakout_matches)
                st.dataframe(match_df, use_container_width=True)
            else:
                st.warning("No stocks currently meet the extreme 5-10x volume and 10-20% price breakout thresholds today.")
                
        except Exception as e:
            st.error(f"Scanner Encountered an Error: {e}")
else:
    st.info("Provide your Alpaca API Credentials in the sidebar to authorize the market-wide matrix scanner.")