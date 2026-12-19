import streamlit as st

st.set_page_config(
    page_title="MetroPT-3 Predictive Maintenance",
    page_icon="⚙️",
    layout="wide"
)

overview = st.Page(
    "app_pages/overview.py",
    title="Overview",
    icon="📊"
)

sensors = st.Page(
    "app_pages/sensor_monitoring.py",
    title="Sensor Monitoring",
    icon="📈"
)

anomaly = st.Page(
    "app_pages/anomaly_detection.py",
    title="Anomaly Detection & Alarms",
    icon="🚨"
)

performance = st.Page(
    "app_pages/model_performance.py",
    title="Model Performance",
    icon="🎯"
)

pg = st.navigation([
    overview,
    sensors,
    anomaly,
    performance
])

pg.run()
