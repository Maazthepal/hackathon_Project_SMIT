import sys
import pathlib

# Ensure project root is on sys.path
_PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from etl.extract import extract_stock
from etl.transform import transform_stock
from analysis.analyze import summarize

# Dashboard Title

st.set_page_config(
    page_title="📈 Real-Time Stock Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📈 Real-Time Stock Price Dashboard")


# Sidebar Filters

st.sidebar.header("Stock Settings")
API_KEY = "UFUUQIDTAX2Q84LF"
symbol = st.sidebar.text_input(label="Stock Symbol", value="AAPL")
interval = st.sidebar.selectbox(
    label="Interval",
    options=["1min", "5min", "15min", "30min", "60min"],
    index=0
)

# Fetch Data Button

if st.sidebar.button("Fetch Data"):
    try:
        raw, cached = extract_stock(symbol, interval, API_KEY)

        if cached:
            st.warning(
                "⚠️ Using cached/sample data (offline or API rate-limited). Results may be stale."
            )

        df = transform_stock(raw)

        # KPI Cards

        st.subheader("Key Metrics")
        col1, col2, col3 = st.columns(3)
        col1.metric("Current Price", f"${df['close'].iloc[-1]:.2f}")
        col2.metric("Daily High", f"${df['high'].max():.2f}")
        col3.metric("Daily Low", f"${df['low'].min():.2f}")

        # Tabs for Charts

        tab1, tab2, tab3, tab4 = st.tabs(
            ["Closing Price", "Volume & OHLC", "Moving Averages", "Candlestick"]
        )

        # --- Tab 1: Closing Price ---
        with tab1:
            fig_close = px.line(df, y="close", title=f"{symbol} Closing Price")
            fig_close.update_layout(
                xaxis_title="Time", yaxis_title="Price (USD)", template="plotly_white"
            )
            st.plotly_chart(fig_close, use_container_width=True)

        # --- Tab 2: Volume & OHLC ---
        with tab2:
            st.markdown("### Trading Volume")
            fig_vol = px.bar(df, y="volume", title=f"{symbol} Volume")
            fig_vol.update_layout(xaxis_title="Time", yaxis_title="Volume", template="plotly_white")
            st.plotly_chart(fig_vol, use_container_width=True)

            st.markdown("### Open / High / Low Prices")
            fig_ohl = px.line(df, y=["open", "high", "low"], title=f"{symbol} OHLC Prices")
            fig_ohl.update_layout(xaxis_title="Time", yaxis_title="Price (USD)", template="plotly_white")
            st.plotly_chart(fig_ohl, use_container_width=True)

        # --- Tab 3: Moving Averages ---
        with tab3:
            df["MA10"] = df["close"].rolling(10).mean()
            df["MA30"] = df["close"].rolling(30).mean()
            fig_ma = px.line(df, y=["close", "MA10", "MA30"], title=f"{symbol} Moving Averages")
            fig_ma.update_layout(xaxis_title="Time", yaxis_title="Price (USD)", template="plotly_white")
            st.plotly_chart(fig_ma, use_container_width=True)

        # --- Tab 4: Candlestick ---
        with tab4:
            fig_candle = go.Figure(
                data=[go.Candlestick(
                    x=df.index,
                    open=df['open'],
                    high=df['high'],
                    low=df['low'],
                    close=df['close']
                )]
            )
            fig_candle.update_layout(
                title=f"{symbol} Candlestick Chart",
                xaxis_title="Time",
                yaxis_title="Price (USD)",
                template="plotly_white"
            )
            st.plotly_chart(fig_candle, use_container_width=True)


        # Statistical Summary
        
        st.subheader("📊 Statistical Summary")
        st.write(summarize(df))

    except Exception as e:
        st.error(str(e))
