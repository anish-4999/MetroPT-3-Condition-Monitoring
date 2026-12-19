import streamlit as st
import pandas as pd
import plotly.graph_objects as go

@st.cache_data
def load_data():
    df = pd.read_csv(
        "metropt+3+dataset/MetroPT3(AirCompressor).csv"
    )
    return df

df = load_data()
df["timestamp"] = pd.to_datetime(df["timestamp"])

st.title("Sensor Monitoring")
st.write("Explore compressor sensor readings.")

st.divider()

st.subheader("Dataset Overview")

st.write("Dataset shape:", df.shape)

st.write("Available sensors and columns:")
st.write(df.columns.tolist())

st.subheader("Raw Data")

st.dataframe(df, use_container_width=True)

st.divider()

st.subheader("Explore compressor sensor behaviour over time.")

st.divider()


sensors = [
    "TP2", "TP3", "H1", "DV_pressure",
    "Reservoirs", "Oil_temperature", "Motor_current"
]

selected_sensor = st.selectbox(
    "Choose a sensor",
    sensors
)


selected_date = st.date_input(
    "Choose a date",
    value=df["timestamp"].min().date(),
    min_value=df["timestamp"].min().date(),
    max_value=df["timestamp"].max().date()
)


day_data = df[
    df["timestamp"].dt.date == selected_date
].copy()

st.subheader(f"{selected_sensor} over time")

if not day_data.empty:

    chart_data = day_data.set_index("timestamp")

    chart_data = chart_data[[selected_sensor]].resample("1min").mean()

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=chart_data.index,
            y=chart_data[selected_sensor],
            mode="lines",
            name=selected_sensor
        )
    )

    events = [
        ("Event 1", "2020-04-18 00:00:00"),
        ("Event 2", "2020-05-29 23:30:00"),
        ("Event 3", "2020-06-05 10:00:00"),
        ("Event 4", "2020-07-15 14:30:00")
    ]

    for event_name, event_time in events:

        event_time = pd.Timestamp(event_time)

        if event_time.date() == selected_date:

            fig.add_vline(
                x=event_time,
                line_dash="dash",
                line_color="red",
                annotation_text=event_name
            )

    fig.update_layout(
        xaxis_title="Time",
        yaxis_title=selected_sensor,
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    st.subheader("Daily Sensor Statistics")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Mean", f"{day_data[selected_sensor].mean():.3f}")

    col2.metric("Std Deviation", f"{day_data[selected_sensor].std():.3f}")

    col3.metric("Minimum", f"{day_data[selected_sensor].min():.3f}")

    col4.metric("Maximum", f"{day_data[selected_sensor].max():.3f}")

    st.caption(f"Total observations: {len(day_data):,}")

else:
    st.warning("No data available for this date.")