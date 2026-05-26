# dashboard.py
import time
import pandas as pd
import sqlite3
import streamlit as st
import plotly.express as px
import joblib
import os
from datetime import datetime

DB_NAME = r"C:\Users\JANHAVI\Downloads\BE_PROJECT\botnet_detection\traffic_logs.db"
pipeline_path = "rf_pipeline.pkl"

# --- Load ML pipeline ---
if os.path.exists(pipeline_path):
    pipeline = joblib.load(pipeline_path)
    st.success("ML pipeline loaded successfully!")
else:
    pipeline = None
    st.warning("ML pipeline not found, predictions will be skipped.")

# --- Streamlit UI Setup ---
st.set_page_config(page_title="🛡️ Botnet Attack Detection Dashboard", layout="wide")
st.title("🛡️ Botnet Attack Detection Dashboard")

password = st.sidebar.text_input("🔐 Admin Password", type="password")

if password != "admin123":
    st.warning("Enter correct password to access logs")
    st.stop()

st.caption("Real-time monitoring of network traffic and suspicious activity")

# --- Sidebar Controls ---
refresh_rate = st.sidebar.slider("Refresh Interval (seconds)", 2, 30, 5)
st.sidebar.info("Adjust refresh rate for live data updates")

# --- Database Connection ---
def get_data():
    conn = sqlite3.connect(DB_NAME)
    query = "SELECT id, src_ip, dst_ip, protocol, length, class, timestamp FROM traffic ORDER BY id DESC LIMIT 1000"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def predict_live(df):
    if pipeline is None or df.empty:
        df["prediction"] = "N/A"
        return df

    # Prepare features matching training
    def ip_to_int(ip):
        try:
            parts = ip.split(".")
            return (int(parts[0]) << 24) + (int(parts[1]) << 16) + (int(parts[2]) << 8) + int(parts[3])
        except:
            return -1

    df["src_ip_num"] = df["src_ip"].apply(ip_to_int)
    df["dst_ip_num"] = df["dst_ip"].apply(ip_to_int)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["hour"] = df["timestamp"].dt.hour
    df["minute"] = df["timestamp"].dt.minute
    df["second"] = df["timestamp"].dt.second

    features = df[["src_ip_num", "dst_ip_num", "protocol", "length", "hour", "minute", "second"]]
    try:
        preds = pipeline.predict(features)
        df["prediction"] = ["Attacked" if p == 1 else "Normal" for p in preds]
    except Exception as e:
        df["prediction"] = "Error"
        st.error(f"Prediction error: {e}")
    return df

# --- Main Dashboard ---
try:
    df = get_data()
    df = predict_live(df)
    ip_filter = st.text_input("🔍 Filter by Source IP")

    if ip_filter:
        df = df[df["src_ip"] == ip_filter]

    if df.empty:
        st.warning("No traffic data available yet.")
    else:
        # Live Traffic Table
        st.subheader("📡 Live Traffic Logs (Most Recent 1000)")
        st.dataframe(df, use_container_width=True, height=400)

        # Protocol Distribution
        st.subheader("📊 Protocol Distribution")
        proto_fig = px.pie(df, names="protocol", title="Protocol Usage", hole=0.4)
        st.plotly_chart(proto_fig, use_container_width=True)

        # Top Source IPs
        st.subheader("🔥 Top Source IPs by Frequency")
        top_src = df["src_ip"].value_counts().head(10).reset_index()
        top_src.columns = ["Source IP", "Count"]
        bar_fig = px.bar(top_src, x="Source IP", y="Count", title="Top Active Source IPs", text="Count")
        st.plotly_chart(bar_fig, use_container_width=True)

        # Download CSV
        csv = df.to_csv(index=False)
        st.download_button("💾 Download CSV", csv, file_name="network_traffic_with_predictions.csv")

except Exception as e:
    st.error(f"Database error: {e}")

# --- Auto-refresh logic ---
st.sidebar.markdown("---")
st.sidebar.button("🔄 Refresh Now")
try:
    time.sleep(refresh_rate)
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()
except Exception as e:
    st.error(f"Auto-refresh error: {e}")
