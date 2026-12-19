
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib
import hashlib
import io
from pathlib import Path

from feature_pipeline import build_features
from model_pipeline import predict_hybrid


PROJECT_DIR = Path(__file__).resolve().parents[1]


def build_alarm_episodes(predictions):

    columns = [
        "Episode",
        "Start_Time",
        "End_Time",
        "Duration_Min",
        "Warning_Windows",
        "Peak_Robust_Score",
        "Peak_AE_Error"
    ]

    if predictions.empty:
        return pd.DataFrame(columns=columns)

    data = predictions.sort_index().copy()

    if not isinstance(data.index, pd.DatetimeIndex):
        raise ValueError("Predictions must have a DatetimeIndex.")

    warning = data["Hybrid_Warning"].fillna(0).astype(int).eq(1)

    time_gap = (
        data.index.to_series()
        .diff()
        .gt(pd.Timedelta(minutes=7.5))
        .fillna(True)
    )

    previous_warning = warning.shift(1, fill_value=False)

    episode_start = warning & (
        ~previous_warning | time_gap
    )

    episode_id = episode_start.cumsum()

    warning_data = data.loc[warning].copy()

    if warning_data.empty:
        return pd.DataFrame(columns=columns)

    warning_data["Episode_ID"] = (
        episode_id.loc[warning].values
    )

    warning_data["Window_End"] = warning_data.index

    episodes = (
        warning_data.groupby("Episode_ID")
        .agg(
            Start_Time=("Window_End", "min"),
            End_Time=("Window_End", "max"),
            Warning_Windows=("Hybrid_Warning", "size"),
            Peak_Robust_Score=("Robust_Score", "max"),
            Peak_AE_Error=("AE_Error", "max")
        )
        .reset_index(drop=True)
    )

    episodes["Duration_Min"] = (
        (episodes["End_Time"] - episodes["Start_Time"])
        .dt.total_seconds() / 60
    ) + 5

    episodes["Episode"] = range(1, len(episodes) + 1)

    return episodes[columns].round(4)


@st.cache_resource
def load_bundle():
    return joblib.load(
        PROJECT_DIR / "final_model_bundle.joblib"
    )


st.title("Anomaly Detection & Alarm History")
st.caption("Robust Statistical Baseline + Autoencoder")


try:
    bundle = load_bundle()
except Exception as e:
    st.error(f"Could not load the saved model: {e}")
    st.stop()


st.divider()
st.subheader("Analyse New Sensor Data")

st.write(
    "Upload raw compressor sensor readings to generate "
    "new anomaly scores and hybrid warnings."
)

uploaded_file = st.file_uploader(
    "Upload raw sensor CSV",
    type=["csv"]
)


result_keys = [
    "new_predictions",
    "new_features",
    "new_episodes",
    "raw_row_count"
]


if uploaded_file is not None:

    uploaded_bytes = uploaded_file.getvalue()

    upload_hash = hashlib.sha256(
        uploaded_bytes
    ).hexdigest()

    if st.session_state.get("upload_hash") != upload_hash:

        st.session_state["upload_hash"] = upload_hash

        for key in result_keys:
            st.session_state.pop(key, None)

    if st.button("Run Anomaly Detection", type="primary"):

        try:
            raw_data = pd.read_csv(
                io.BytesIO(uploaded_bytes)
            )

            with st.spinner(
                "Creating features and detecting anomalies..."
            ):

                new_features = build_features(raw_data)

                if new_features.empty:
                    raise ValueError(
                        "No valid five-minute windows were generated."
                    )

                expected_columns = bundle["feature_columns"]

                missing_columns = [
                    col for col in expected_columns
                    if col not in new_features.columns
                ]

                extra_columns = [
                    col for col in new_features.columns
                    if col not in expected_columns
                ]

                if missing_columns or extra_columns:
                    raise ValueError(
                        f"Feature mismatch. Missing: {missing_columns}. "
                        f"Extra: {extra_columns}."
                    )

                new_features = new_features[expected_columns]

                new_predictions = predict_hybrid(
                    new_features,
                    bundle
                )

                new_episodes = build_alarm_episodes(
                    new_predictions
                )

            st.session_state["new_predictions"] = new_predictions
            st.session_state["new_features"] = new_features
            st.session_state["new_episodes"] = new_episodes
            st.session_state["raw_row_count"] = len(raw_data)

            st.success(
                "Anomaly detection completed successfully!"
            )

        except Exception as e:

            for key in result_keys:
                st.session_state.pop(key, None)

            st.error(f"Processing failed: {e}")


if uploaded_file is None:

    for key in result_keys:
        st.session_state.pop(key, None)

    st.info(
        "Upload a raw sensor CSV and click Run Anomaly Detection."
    )


if st.session_state.get("new_predictions") is not None:

    new_predictions = st.session_state["new_predictions"]
    new_features = st.session_state["new_features"]
    new_episodes = st.session_state["new_episodes"]

    st.divider()
    st.subheader("Anomaly Detection Summary")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Raw Sensor Rows",
        f"{st.session_state['raw_row_count']:,}"
    )

    col2.metric(
        "Valid 5-Minute Windows",
        f"{len(new_features):,}"
    )

    col3.metric(
        "Hybrid Warning Windows",
        f"{new_predictions['Hybrid_Warning'].sum():,}"
    )

    col4.metric(
        "Alarm Episodes",
        f"{len(new_episodes):,}"
    )

    col5.metric(
        "Warning Rate",
        f"{new_predictions['Hybrid_Warning'].mean() * 100:.2f}%"
    )

    st.caption(
        f"The model generated {new_features.shape[1]} features "
        "for each valid window."
    )


    st.divider()
    st.subheader("Robust Statistical Anomaly Score")

    robust_hourly = (
        new_predictions["Robust_Score"]
        .resample("1h")
        .median()
    )

    fig, ax = plt.subplots(figsize=(14, 5))

    ax.plot(
        robust_hourly.index,
        robust_hourly.values,
        label="Hourly Median Robust Score",
        linewidth=1
    )

    ax.axhline(
        y=bundle["robust_threshold"],
        color="red",
        linestyle="--",
        label="Robust Threshold"
    )

    ax.set_xlabel("Time")
    ax.set_ylabel("Anomaly Score")
    ax.legend()
    ax.grid(alpha=0.3)

    fig.autofmt_xdate()
    plt.tight_layout()

    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "Hourly median is shown for visualisation. "
        "Anomaly detection is performed on individual five-minute windows."
    )


    st.divider()
    st.subheader("Autoencoder Reconstruction Error")

    ae_hourly = (
        new_predictions["AE_Error"]
        .resample("1h")
        .median()
    )

    fig, ax = plt.subplots(figsize=(14, 5))

    ax.plot(
        ae_hourly.index,
        ae_hourly.values,
        label="Hourly Median Reconstruction Error",
        linewidth=1
    )

    ax.axhline(
        y=bundle["ae_threshold"],
        color="red",
        linestyle="--",
        label="Autoencoder Threshold"
    )

    ax.set_xlabel("Time")
    ax.set_ylabel("Reconstruction Error")
    ax.legend()
    ax.grid(alpha=0.3)

    fig.autofmt_xdate()
    plt.tight_layout()

    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "Hourly median is shown for visualisation. "
        "The threshold is applied to individual five-minute windows."
    )


    st.divider()
    st.subheader("Hybrid Warning Timeline")

    fig, axes = plt.subplots(
        3, 1,
        figsize=(14, 8),
        sharex=True
    )

    warning_columns = [
        ("Robust_Rule_B", "Robust Rule B"),
        ("AE_Rule_B", "Autoencoder Rule B"),
        ("Hybrid_Warning", "Final Hybrid Warning")
    ]

    for ax, (column, title) in zip(
        axes,
        warning_columns
    ):

        ax.step(
            new_predictions.index,
            new_predictions[column],
            where="post"
        )

        ax.set_ylabel("Warning")
        ax.set_title(title)
        ax.set_yticks([0, 1])
        ax.set_ylim(-0.1, 1.1)
        ax.grid(alpha=0.3)

    axes[-1].set_xlabel("Time")

    fig.autofmt_xdate()
    plt.tight_layout()

    st.pyplot(fig)
    plt.close(fig)


    st.divider()
    st.subheader("Detected Alarm Episodes")

    st.write(
        "Consecutive hybrid warning windows grouped into "
        "individual alarm episodes."
    )

    st.caption(
        "A new episode starts when the warning changes from 0 to 1. "
        "A warning returning to 0 or a data gap exceeding 7.5 minutes "
        "ends the episode."
    )

    if not new_episodes.empty:

        st.dataframe(
            new_episodes,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Alarm Episodes",
            data=new_episodes.to_csv(index=False).encode("utf-8"),
            file_name="new_alarm_episodes.csv",
            mime="text/csv"
        )

    else:

        st.success(
            "No alarm episodes detected in the uploaded data."
        )


    st.divider()
    st.subheader("New Anomaly Results")

    st.dataframe(
        new_predictions
        .rename_axis("Window_End")
        .reset_index()
        .tail(100),
        use_container_width=True
    )

    anomaly_csv = (
        new_predictions
        .rename_axis("Window_End")
        .reset_index()
        .to_csv(index=False)
        .encode("utf-8")
    )

    st.download_button(
        "Download Anomaly Results",
        data=anomaly_csv,
        file_name="new_anomaly_results.csv",
        mime="text/csv"
    )


    with st.expander("Preview Engineered Features"):

        st.write(
            "The model received these 50 features:"
        )

        st.dataframe(
            new_features.tail(10),
            use_container_width=True
        )


    st.info(
        "A hybrid warning indicates persistent abnormal behaviour. "
        "It does not confirm that a compressor failure will occur."
    )
