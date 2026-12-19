import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

st.title("Model Performance")
st.caption("Retrospective Evaluation of Anomaly Detection Models")

st.divider()
st.subheader("Hybrid Model Evaluation Metrics")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Precision", "8.88%")
col2.metric("Recall", "28.04%")
col3.metric("F1 Score", "13.49%")
col4.metric("Specificity", "91.39%")
col5.metric("Accuracy", "89.55%")

st.divider()
st.subheader("Confusion Matrix")

confusion_matrix = np.array([
    [29857, 2812],
    [703, 274]
])

fig, ax = plt.subplots(figsize=(7, 5))

image = ax.imshow(confusion_matrix, cmap="Blues")

ax.set_xticks([0, 1])
ax.set_xticklabels(["Predicted Normal", "Predicted Warning"])

ax.set_yticks([0, 1])
ax.set_yticklabels(["Actual Normal", "Actual Warning"])

ax.set_xlabel("Predicted Class")
ax.set_ylabel("Actual Class")
ax.set_title("Hybrid Model Confusion Matrix")

for i in range(2):
    for j in range(2):
        ax.text(
            j, i,
            f"{confusion_matrix[i, j]:,}",
            ha="center",
            va="center",
            color="black",
            fontsize=12
        )

plt.colorbar(image)
plt.tight_layout()

st.pyplot(fig)
plt.close(fig)

st.caption(
    "Confusion matrix is calculated on labelled windows only. "
    "Unlabelled windows are excluded."
)

st.divider()
st.subheader("Classification Results")

results = pd.DataFrame({
    "Classification": [
        "True Positive",
        "False Positive",
        "True Negative",
        "False Negative"
    ],
    "Windows": [
        274,
        2812,
        29857,
        703
    ]
})

st.dataframe(results, use_container_width=True)

st.divider()
st.subheader("Failure Event Detection")

event_results = pd.DataFrame({
    "Event": ["Event 1", "Event 2", "Event 3", "Event 4"],
    "Robust": ["Missed", "0.63 h", "Missed", "12.12 h"],
    "Autoencoder": ["14.36 h", "Missed", "Missed", "Missed"],
    "Hybrid": ["14.36 h", "0.63 h", "Missed", "12.12 h"]
})

st.dataframe(event_results, use_container_width=True)

st.caption("Values represent the first warning lead time before failure. Missed means no warning was detected within the evaluated pre-failure window.")

st.divider()
st.subheader("Model Comparison")

comparison = pd.DataFrame({
    "Metric": [
        "Failure Events Detected",
        "Events Missed",
        "Events Warned ≥2h Early",
        "Normal Alarm Episodes",
        "Unlabelled Alarm Episodes",
        "Normal Alarm Episodes / Day"
    ],
    "Robust Baseline": [
        "2 / 4",
        "2",
        "1 / 4",
        "80",
        "7",
        "0.52"
    ],
    "Autoencoder": [
        "1 / 4",
        "3",
        "1 / 4",
        "16",
        "0",
        "0.10"
    ],
    "Hybrid": [
        "3 / 4",
        "1",
        "2 / 4",
        "94",
        "7",
        "0.61"
    ]
})

st.dataframe(comparison, use_container_width=True)

st.divider()
st.subheader("Project Limitations")

st.warning(
    "Only four documented failure events were available for retrospective "
    "evaluation. The hybrid model improved event coverage but produced "
    "many false-positive warning windows. Its results do not establish "
    "reliable generalisation to unseen failures or production readiness."
)

st.info(
    "The hybrid model was selected for its higher event-level detection "
    "coverage, not because it achieved the highest precision or the "
    "lowest false-alarm burden."
)