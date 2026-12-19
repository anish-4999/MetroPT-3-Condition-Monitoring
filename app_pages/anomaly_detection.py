
# import streamlit as st
# import pandas as pd
# import numpy as np
# import matplotlib.pyplot as plt
# import joblib
# import hashlib
# import gc
# from pathlib import Path

# from feature_pipeline import build_features, REQUIRED_RAW_COLUMNS
# from model_pipeline import predict_hybrid


# PROJECT_DIR = Path(__file__).resolve().parents[1]


# def get_upload_hash(uploaded_file):

#     hasher = hashlib.sha256()

#     uploaded_file.seek(0)

#     while True:
#         chunk = uploaded_file.read(8 * 1024 * 1024)

#         if not chunk:
#             break

#         hasher.update(chunk)

#     uploaded_file.seek(0)

#     return hasher.hexdigest()


# def build_alarm_episodes(predictions):

#     columns = [
#         "Episode",
#         "Start_Time",
#         "End_Time",
#         "Duration_Min",
#         "Warning_Windows",
#         "Peak_Robust_Score",
#         "Peak_AE_Error"
#     ]

#     if predictions.empty:
#         return pd.DataFrame(columns=columns)

#     data = predictions.sort_index()

#     warning = data["Hybrid_Warning"].fillna(0).astype(int).eq(1)

#     time_gap = (
#         data.index.to_series()
#         .diff()
#         .gt(pd.Timedelta(minutes=7.5))
#         .fillna(True)
#     )

#     previous_warning = warning.shift(1, fill_value=False)

#     episode_start = warning & (
#         ~previous_warning | time_gap
#     )

#     episode_id = episode_start.cumsum()

#     warning_data = data.loc[warning].copy()

#     if warning_data.empty:
#         return pd.DataFrame(columns=columns)

#     warning_data["Episode_ID"] = episode_id.loc[warning].values
#     warning_data["Window_End"] = warning_data.index

#     episodes = (
#         warning_data.groupby("Episode_ID")
#         .agg(
#             Start_Time=("Window_End", "min"),
#             End_Time=("Window_End", "max"),
#             Warning_Windows=("Hybrid_Warning", "size"),
#             Peak_Robust_Score=("Robust_Score", "max"),
#             Peak_AE_Error=("AE_Error", "max")
#         )
#         .reset_index(drop=True)
#     )

#     episodes["Duration_Min"] = (
#         (episodes["End_Time"] - episodes["Start_Time"])
#         .dt.total_seconds() / 60
#     ) + 5

#     episodes["Episode"] = range(1, len(episodes) + 1)

#     return episodes[columns].round(4)


# @st.cache_resource
# def load_bundle():

#     return joblib.load(
#         PROJECT_DIR / "final_model_bundle.joblib"
#     )


# st.title("Anomaly Detection & Alarm History")
# st.caption("Robust Statistical Baseline + Autoencoder")


# try:
#     bundle = load_bundle()

# except Exception as e:

#     st.error(f"Could not load the saved model: {e}")
#     st.stop()


# st.divider()

# st.subheader("Analyse New Sensor Data")

# st.write(
#     "Upload raw compressor sensor readings to generate "
#     "new anomaly scores and hybrid warnings."
# )

# uploaded_file = st.file_uploader(
#     "Upload raw sensor CSV",
#     type=["csv", "gz"]
# )


# result_keys = [
#     "new_predictions",
#     "new_episodes",
#     "new_features_preview",
#     "new_features_count",
#     "raw_row_count"
# ]


# if uploaded_file is not None:

#     upload_hash = get_upload_hash(uploaded_file)

#     if st.session_state.get("upload_hash") != upload_hash:

#         st.session_state["upload_hash"] = upload_hash

#         for key in result_keys:
#             st.session_state.pop(key, None)

#     if st.button("Run Anomaly Detection", type="primary"):

#         try:

#             compression = (
#                 "gzip"
#                 if uploaded_file.name.lower().endswith(".gz")
#                 else None
#             )

#             with st.spinner(
#                 "Loading sensor data and generating anomaly scores..."
#             ):

#                 uploaded_file.seek(0)

#                 raw_data = pd.read_csv(
#                     uploaded_file,
#                     compression=compression,
#                     usecols=REQUIRED_RAW_COLUMNS,
#                     parse_dates=["timestamp"]
#                 )

#                 raw_row_count = len(raw_data)

#                 new_features = build_features(raw_data)

#                 del raw_data
#                 gc.collect()

#                 if new_features.empty:

#                     raise ValueError(
#                         "No valid five-minute windows were generated."
#                     )

#                 expected_columns = bundle["feature_columns"]

#                 missing_columns = [
#                     col for col in expected_columns
#                     if col not in new_features.columns
#                 ]

#                 extra_columns = [
#                     col for col in new_features.columns
#                     if col not in expected_columns
#                 ]

#                 if missing_columns or extra_columns:

#                     raise ValueError(
#                         f"Feature mismatch. Missing: {missing_columns}. "
#                         f"Extra: {extra_columns}."
#                     )

#                 new_features = new_features[expected_columns]

#                 new_features_count = len(new_features)

#                 new_features_preview = new_features.tail(10).copy()

#                 new_predictions = predict_hybrid(
#                     new_features,
#                     bundle
#                 )

#                 del new_features
#                 gc.collect()

#                 new_episodes = build_alarm_episodes(
#                     new_predictions
#                 )

#             st.session_state["new_predictions"] = new_predictions
#             st.session_state["new_episodes"] = new_episodes
#             st.session_state["new_features_preview"] = new_features_preview
#             st.session_state["new_features_count"] = new_features_count
#             st.session_state["raw_row_count"] = raw_row_count

#             del new_features_preview
#             del new_predictions
#             del new_episodes

#             gc.collect()

#             st.success(
#                 "Anomaly detection completed successfully!"
#             )

#         except MemoryError:

#             gc.collect()

#             st.error(
#                 "The dataset exceeded the available memory. "
#                 "Try processing a smaller chronological section "
#                 "of the sensor data."
#             )

#         except Exception as e:

#             for key in result_keys:
#                 st.session_state.pop(key, None)

#             st.error(f"Processing failed: {e}")


# if uploaded_file is None:

#     for key in result_keys:
#         st.session_state.pop(key, None)

#     st.info(
#         "Upload a raw sensor CSV and click Run Anomaly Detection."
#     )


# if st.session_state.get("new_predictions") is not None:

#     new_predictions = st.session_state["new_predictions"]
#     new_episodes = st.session_state["new_episodes"]

#     new_features_preview = st.session_state["new_features_preview"]

#     new_features_count = st.session_state["new_features_count"]

#     st.divider()
#     st.subheader("Anomaly Detection Summary")

#     col1, col2, col3, col4, col5 = st.columns(5)

#     col1.metric(
#         "Raw Sensor Rows",
#         f"{st.session_state['raw_row_count']:,}"
#     )

#     col2.metric(
#         "Valid 5-Minute Windows",
#         f"{new_features_count:,}"
#     )

#     col3.metric(
#         "Hybrid Warning Windows",
#         f"{new_predictions['Hybrid_Warning'].sum():,}"
#     )

#     col4.metric(
#         "Alarm Episodes",
#         f"{len(new_episodes):,}"
#     )

#     col5.metric(
#         "Warning Rate",
#         f"{new_predictions['Hybrid_Warning'].mean() * 100:.2f}%"
#     )

#     st.caption(
#         "The model generates 50 engineered features per valid window."
#     )


#     st.divider()
#     st.subheader("Robust Statistical Anomaly Score")

#     robust_hourly = (
#         new_predictions["Robust_Score"]
#         .resample("1h")
#         .median()
#     )

#     fig, ax = plt.subplots(figsize=(14, 5))

#     ax.plot(
#         robust_hourly.index,
#         robust_hourly.values,
#         label="Hourly Median Robust Score",
#         linewidth=1
#     )

#     ax.axhline(
#         y=bundle["robust_threshold"],
#         color="red",
#         linestyle="--",
#         label="Robust Threshold"
#     )

#     ax.set_xlabel("Time")
#     ax.set_ylabel("Anomaly Score")
#     ax.legend()
#     ax.grid(alpha=0.3)

#     fig.autofmt_xdate()
#     plt.tight_layout()

#     st.pyplot(fig)
#     plt.close(fig)


#     st.caption(
#         "Hourly median is used only for visualisation. "
#         "Detection operates on individual five-minute windows."
#     )


#     st.divider()
#     st.subheader("Autoencoder Reconstruction Error")

#     ae_hourly = (
#         new_predictions["AE_Error"]
#         .resample("1h")
#         .median()
#     )

#     fig, ax = plt.subplots(figsize=(14, 5))

#     ax.plot(
#         ae_hourly.index,
#         ae_hourly.values,
#         label="Hourly Median Reconstruction Error",
#         linewidth=1
#     )

#     ax.axhline(
#         y=bundle["ae_threshold"],
#         color="red",
#         linestyle="--",
#         label="Autoencoder Threshold"
#     )

#     ax.set_xlabel("Time")
#     ax.set_ylabel("Reconstruction Error")
#     ax.legend()
#     ax.grid(alpha=0.3)

#     fig.autofmt_xdate()
#     plt.tight_layout()

#     st.pyplot(fig)
#     plt.close(fig)


#     st.caption(
#         "The threshold is applied to individual five-minute "
#         "reconstruction errors, not hourly medians."
#     )


#     st.divider()
#     st.subheader("Hybrid Warning Timeline")

#     fig, axes = plt.subplots(
#         3, 1,
#         figsize=(14, 8),
#         sharex=True
#     )

#     warning_columns = [
#         ("Robust_Rule_B", "Robust Rule B"),
#         ("AE_Rule_B", "Autoencoder Rule B"),
#         ("Hybrid_Warning", "Final Hybrid Warning")
#     ]

#     for ax, (column, title) in zip(axes, warning_columns):

#         ax.step(
#             new_predictions.index,
#             new_predictions[column],
#             where="post"
#         )

#         ax.set_ylabel("Warning")
#         ax.set_title(title)
#         ax.set_yticks([0, 1])
#         ax.set_ylim(-0.1, 1.1)
#         ax.grid(alpha=0.3)

#     axes[-1].set_xlabel("Time")

#     fig.autofmt_xdate()
#     plt.tight_layout()

#     st.pyplot(fig)
#     plt.close(fig)


#     st.divider()
#     st.subheader("Detected Alarm Episodes")

#     st.caption(
#         "An episode begins when the hybrid warning changes from 0 to 1. "
#         "It ends when the warning returns to 0 or a data gap exceeds "
#         "7.5 minutes."
#     )

#     if not new_episodes.empty:

#         st.dataframe(
#             new_episodes,
#             use_container_width=True,
#             hide_index=True
#         )

#         st.download_button(
#             "Download Alarm Episodes",
#             data=new_episodes.to_csv(index=False).encode("utf-8"),
#             file_name="new_alarm_episodes.csv",
#             mime="text/csv"
#         )

#     else:

#         st.success(
#             "No alarm episodes detected in the uploaded data."
#         )


#     st.divider()
#     st.subheader("New Anomaly Results")

#     st.dataframe(
#         new_predictions
#         .rename_axis("Window_End")
#         .reset_index()
#         .tail(100),
#         use_container_width=True
#     )

#     anomaly_csv = (
#         new_predictions
#         .rename_axis("Window_End")
#         .reset_index()
#         .to_csv(index=False)
#         .encode("utf-8")
#     )

#     st.download_button(
#         "Download Anomaly Results",
#         data=anomaly_csv,
#         file_name="new_anomaly_results.csv",
#         mime="text/csv"
#     )


#     with st.expander("Preview Engineered Features"):

#         st.write(
#             "The model received these 50 engineered features."
#         )

#         st.dataframe(
#             new_features_preview,
#             use_container_width=True
#         )


#     st.info(
#         "A hybrid warning indicates persistent abnormal behaviour. "
#         "It does not confirm that a compressor failure will occur."
#     )







import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import joblib
import hashlib
import gc
from pathlib import Path

from feature_pipeline import (
    build_features,
    REQUIRED_RAW_COLUMNS,
    DIGITAL_COLS
)

from model_pipeline import predict_hybrid


PROJECT_DIR = Path(__file__).resolve().parents[1]


def get_upload_hash(uploaded_file):

    """Hash the upload in small reads without creating another full-size copy."""

    hasher = hashlib.sha256()

    uploaded_file.seek(0)

    while True:

        chunk = uploaded_file.read(8 * 1024 * 1024)

        if not chunk:
            break

        hasher.update(chunk)

    uploaded_file.seek(0)

    return hasher.hexdigest()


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

    data = predictions.sort_index()

    warning = (
        data["Hybrid_Warning"]
        .fillna(0)
        .astype(int)
        .eq(1)
    )

    time_gap = (
        data.index.to_series()
        .diff()
        .gt(pd.Timedelta(minutes=7.5))
        .fillna(True)
    )

    previous_warning = warning.shift(
        1,
        fill_value=False
    )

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
        warning_data.groupby(
            "Episode_ID",
            sort=False
        )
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

    episodes["Episode"] = range(
        1,
        len(episodes) + 1
    )

    episodes[
        [
            "Duration_Min",
            "Peak_Robust_Score",
            "Peak_AE_Error"
        ]
    ] = episodes[
        [
            "Duration_Min",
            "Peak_Robust_Score",
            "Peak_AE_Error"
        ]
    ].round(4)

    return episodes[columns]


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
    type=["csv", "gz"]
)


result_keys = [
    "new_predictions",
    "new_episodes",
    "new_features_preview",
    "new_features_count",
    "raw_row_count"
]


if uploaded_file is not None:

    upload_hash = get_upload_hash(uploaded_file)

    if st.session_state.get("upload_hash") != upload_hash:

        st.session_state["upload_hash"] = upload_hash

        for key in result_keys:
            st.session_state.pop(key, None)

    if st.button("Run Anomaly Detection", type="primary"):

        raw_data = None
        new_features = None

        try:

            compression = (
                "gzip"
                if uploaded_file.name.lower().endswith(".gz")
                else None
            )

            # Digital signals are binary in the MetroPT-3 dataset.
            # int8 reduces raw dataset memory usage.

            digital_dtypes = {
                column: "int8"
                for column in DIGITAL_COLS
            }

            with st.spinner(
                "Loading sensor data and generating anomaly scores..."
            ):

                uploaded_file.seek(0)

                raw_data = pd.read_csv(
                    uploaded_file,
                    compression=compression,
                    usecols=REQUIRED_RAW_COLUMNS,
                    parse_dates=["timestamp"],
                    dtype=digital_dtypes
                )

                raw_row_count = len(raw_data)

                # Reuse the loaded dataframe to avoid another full copy.

                new_features = build_features(
                    raw_data,
                    copy_input=False
                )

                del raw_data
                raw_data = None

                gc.collect()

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

                new_features_count = len(new_features)

                new_features_preview = (
                    new_features.tail(10).copy()
                )

                new_predictions = predict_hybrid(
                    new_features,
                    bundle
                )

                del new_features
                new_features = None

                gc.collect()

                new_episodes = build_alarm_episodes(
                    new_predictions
                )

            st.session_state["new_predictions"] = new_predictions

            st.session_state["new_episodes"] = new_episodes

            st.session_state["new_features_preview"] = (
                new_features_preview
            )

            st.session_state["new_features_count"] = (
                new_features_count
            )

            st.session_state["raw_row_count"] = raw_row_count

            del new_features_preview
            del new_predictions
            del new_episodes

            gc.collect()

            st.success(
                "Anomaly detection completed successfully!"
            )

        except MemoryError:

            for key in result_keys:
                st.session_state.pop(key, None)

            st.error(
                "The dataset exceeded the available memory. "
                "Try processing a smaller chronological section "
                "of the sensor data."
            )

        except Exception as e:

            for key in result_keys:
                st.session_state.pop(key, None)

            st.error(f"Processing failed: {e}")

        finally:

            if raw_data is not None:
                del raw_data

            if new_features is not None:
                del new_features

            gc.collect()


elif uploaded_file is None:

    for key in result_keys:
        st.session_state.pop(key, None)

    st.info(
        "Upload a raw sensor CSV and click Run Anomaly Detection."
    )


if st.session_state.get("new_predictions") is not None:

    new_predictions = st.session_state["new_predictions"]

    new_episodes = st.session_state["new_episodes"]

    new_features_preview = (
        st.session_state["new_features_preview"]
    )

    new_features_count = (
        st.session_state["new_features_count"]
    )

    st.divider()

    st.subheader("Anomaly Detection Summary")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Raw Sensor Rows",
        f"{st.session_state['raw_row_count']:,}"
    )

    col2.metric(
        "Valid 5-Minute Windows",
        f"{new_features_count:,}"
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
        "The model generates 50 engineered features per valid window."
    )

    # Robust statistical anomaly score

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
        "Hourly median is used only for visualisation. "
        "Detection operates on individual five-minute windows."
    )

    # Autoencoder reconstruction error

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
        "The threshold is applied to individual five-minute "
        "reconstruction errors, not hourly medians."
    )

    # Hybrid warning timeline

    st.divider()

    st.subheader("Hybrid Warning Timeline")

    fig, axes = plt.subplots(
        3,
        1,
        figsize=(14, 8),
        sharex=True
    )

    warning_columns = [
        ("Robust_Rule_B", "Robust Rule B"),
        ("AE_Rule_B", "Autoencoder Rule B"),
        ("Hybrid_Warning", "Final Hybrid Warning")
    ]

    for ax, (column, title) in zip(axes, warning_columns):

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

    # Alarm episodes

    st.divider()

    st.subheader("Detected Alarm Episodes")

    st.caption(
        "An episode begins when the hybrid warning changes from 0 to 1. "
        "It ends when the warning returns to 0 or a data gap exceeds "
        "7.5 minutes."
    )

    if not new_episodes.empty:

        st.dataframe(
            new_episodes,
            width="stretch",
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

    # Anomaly results

    st.divider()

    st.subheader("New Anomaly Results")

    st.dataframe(
        new_predictions
        .rename_axis("Window_End")
        .reset_index()
        .tail(100),
        width="stretch"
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

    # Engineered feature preview

    with st.expander("Preview Engineered Features"):

        st.write(
            "The model received these 50 engineered features."
        )

        st.dataframe(
            new_features_preview,
            width="stretch"
        )

    st.info(
        "A hybrid warning indicates persistent abnormal behaviour. "
        "It does not confirm that a compressor failure will occur."
    )