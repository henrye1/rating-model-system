import streamlit as st
import pandas as pd
import requests
import plotly.express as px

st.set_page_config(page_title="Rating Model Dashboard", layout="wide")

st.title("📊 Rating Model Production Dashboard")

# Sidebar for status
st.sidebar.header("System Status")
try:
    response = requests.get("http://api:8000/health")
    if response.status_code == 200:
        st.sidebar.success("API: Online")
    else:
        st.sidebar.error("API: Error")
except:
    st.sidebar.warning("API: Connecting...")

# Main Content
col1, col2 = st.columns(2)

with col1:
    st.subheader("Model Performance")
    st.info("Connect your training data to see live metrics.")

with col2:
    st.subheader("Active A/B Tests")
    st.write("No active tests found.")

st.divider()
st.write("Logged in as: Admin")