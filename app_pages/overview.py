import streamlit as st

st.title("MetroPT-3 Compressor Anomaly Detection and Early-Warning System")
st.caption("Air Compressor | Hybrid Anomaly Detection")

st.divider()

st.subheader("Model Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Failure Events Detected", "3 / 4")
col2.metric("Early Warnings (≥2h)", "2 / 4")
col3.metric("Normal Alarm Episodes", "94")
col4.metric("False Alarms / Day", "~0.61")

# with col1:
#     st.write("Failure Events Detected")
#     st.subheader("3/4")

# with col2:
#     st.write("Early Warnings (≥2h)")
#     st.subheader("2 / 4")

# with col3:
#     st.write("Normal Alarm Episodes")
#     st.subheader("94")

# with col4:
#     st.write("False Alarms / Day")
#     st.subheader("0.61")

st.divider()

st.subheader("Failure Event Summary")

event_data = [
    {"Event": "Event 1", "Warning Lead Time": "14.36 hours", "Status": "Detected"},
    {"Event": "Event 2", "Warning Lead Time": "0.63 hours", "Status": "Detected"},
    {"Event": "Event 3", "Warning Lead Time": "—", "Status": "Missed"},
    {"Event": "Event 4", "Warning Lead Time": "12.12 hours", "Status": "Detected"}
]

st.table(event_data)

st.divider()

st.subheader("About the Model")

st.write(
    "The system combines a Robust Statistical Baseline "
    "and an Autoencoder to identify abnormal compressor behaviour."
)

st.info(
    "This is a retrospective prototype evaluated on four "
    "documented failure events. It is not a live monitoring system."
)