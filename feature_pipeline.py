# import numpy as np
# import pandas as pd


# SENSOR_COLS = [
#     "TP2", "TP3", "H1", "DV_pressure",
#     "Reservoirs", "Oil_temperature", "Motor_current"
# ]

# DIGITAL_COLS = ["COMP", "DV_eletric", "MPG", "LPS", "Caudal_impulses"]

# REQUIRED_RAW_COLUMNS = ["timestamp"] + SENSOR_COLS + DIGITAL_COLS

# BASE_FEATURE_COLUMNS = [
#     "TP2_mean", "TP2_std", "TP2_min", "TP2_max",
#     "TP3_mean", "TP3_std", "TP3_min", "TP3_max",
#     "H1_mean", "H1_std", "H1_min", "H1_max",
#     "DV_pressure_mean", "DV_pressure_std", "DV_pressure_min", "DV_pressure_max",
#     "Reservoirs_mean", "Reservoirs_std", "Reservoirs_min", "Reservoirs_max",
#     "Oil_temperature_mean", "Oil_temperature_std", "Oil_temperature_min", "Oil_temperature_max",
#     "Motor_current_mean", "Motor_current_std", "Motor_current_min", "Motor_current_max",
#     "TP2_roll_std_10m", "TP3_roll_std_10m", "H1_roll_std_10m",
#     "DV_pressure_roll_std_10m", "Reservoirs_roll_std_10m",
#     "Motor_current_roll_std_10m", "Oil_temperature_roll_std_10m",
#     "Duty_Cycle", "Starts_Per_Hour", "Avg_Loaded_Duration_Min",
#     "Pressure_Decay_Rate", "Pressure_Recovery_Rate",
#     "High_State_Percentage", "MPG_Activation_Frequency",
#     "LPS_Activation_Frequency", "Pressure_Tracking_Error",
#     "Loaded_Fraction", "State_00_Fraction", "State_11_Fraction"
# ]

# MISSING_FEATURE_COLUMNS = [
#     "Avg_Loaded_Duration_Min_Missing",
#     "Pressure_Decay_Rate_Missing",
#     "Pressure_Recovery_Rate_Missing"
# ]

# MODEL_FEATURE_COLUMNS = BASE_FEATURE_COLUMNS + MISSING_FEATURE_COLUMNS

# KEYS = ["Segment_ID", "Window_ID"]


# def _calculate_duty_cycle(data):
#     data = data.sort_values("timestamp").copy()

#     data["duration"] = (
#         data["timestamp"].shift(-1) - data["timestamp"]
#     ).dt.total_seconds()

#     data["duration"] = data["duration"].clip(upper=30)
#     data["duration"] = data["duration"].fillna(data["duration"].median())

#     loaded = (data["COMP"] == 0) & (data["DV_eletric"] == 1)

#     loaded_time = data.loc[loaded, "duration"].sum()
#     total_time = data["duration"].sum()

#     if total_time <= 0:
#         return np.nan

#     return (loaded_time / total_time) * 100


# def _calculate_avg_loaded_duration(data):
#     data = data.sort_values("timestamp").copy()

#     loaded = (data["COMP"] == 0) & (data["DV_eletric"] == 1)
#     groups = (loaded != loaded.shift()).cumsum()

#     loaded_data = data[loaded].copy()
#     if loaded_data.empty:
#         return np.nan

#     loaded_data["group"] = groups.loc[loaded_data.index]

#     cycle_durations = (
#         loaded_data.groupby("group")["timestamp"]
#         .agg(["min", "max"])
#     )

#     durations = (
#         cycle_durations["max"] - cycle_durations["min"]
#     ).dt.total_seconds()

#     if durations.empty:
#         return np.nan

#     return durations.mean() / 60


# def _calculate_pressure_rate(data, state_mask, negative_slope):
#     data = data.sort_values("timestamp").copy()
#     data["state"] = state_mask.astype(bool)

#     data["group"] = (
#         data["state"] != data["state"].shift()
#     ).cumsum()

#     rates = []

#     for group_id in data["group"].unique():
#         cycle = data[
#             (data["group"] == group_id) &
#             (data["state"])
#         ]

#         if len(cycle) < 2:
#             continue

#         time_minutes = (
#             cycle["timestamp"] - cycle["timestamp"].iloc[0]
#         ).dt.total_seconds() / 60

#         pressure = cycle["Reservoirs"]

#         slope = np.polyfit(time_minutes, pressure, 1)[0]
#         rates.append(-slope if negative_slope else slope)

#     if not rates:
#         return np.nan

#     return float(np.mean(rates))


# def _calculate_window_indicators(data):
#     data = data.sort_values("timestamp").copy()

#     duration_hours = (
#         (data["timestamp"].max() - data["timestamp"].min())
#         .total_seconds() / 3600
#     )

#     loaded = (data["COMP"] == 0) & (data["DV_eletric"] == 1)
#     offload = (data["COMP"] == 1) & (data["DV_eletric"] == 0)

#     if duration_hours <= 0:
#         starts_per_hour = np.nan
#         mpg_frequency = np.nan
#         lps_frequency = np.nan
#     else:
#         starts_per_hour = data["Loaded_Start"].sum() / duration_hours
#         mpg_frequency = data["MPG_Activation"].sum() / duration_hours
#         lps_frequency = data["LPS_Activation"].sum() / duration_hours

#     return pd.Series({
#         "Duty_Cycle": _calculate_duty_cycle(data),
#         "Starts_Per_Hour": starts_per_hour,
#         "Avg_Loaded_Duration_Min": _calculate_avg_loaded_duration(data),
#         "Pressure_Decay_Rate": _calculate_pressure_rate(
#             data, offload, negative_slope=True
#         ),
#         "Pressure_Recovery_Rate": _calculate_pressure_rate(
#             data, loaded, negative_slope=False
#         ),
#         "High_State_Percentage": (
#             (data["Caudal_impulses"] == 1).sum() / len(data)
#         ) * 100,
#         "MPG_Activation_Frequency": mpg_frequency,
#         "LPS_Activation_Frequency": lps_frequency,
#         "Pressure_Tracking_Error": (
#             data["TP3"] - data["Reservoirs"]
#         ).abs().mean()
#     })


# def build_features(raw_data, exclude_known_failure_intervals=False):
#     """
#     Convert raw MetroPT-3 sensor readings into the exact 50 model inputs.

#     By default, all uploaded readings are retained, including any failure
#     periods. Set exclude_known_failure_intervals=True only when reproducing
#     the historical training-data preparation from the original notebook.

#     Returns one row per valid five-minute window, indexed by Window_End.
#     The timestamp index is metadata for chronological ordering and persistence;
#     it is not included among the 50 model features.
#     """
#     missing_columns = [
#         col for col in REQUIRED_RAW_COLUMNS
#         if col not in raw_data.columns
#     ]

#     if missing_columns:
#         raise ValueError(
#             "The uploaded CSV is missing required columns: "
#             + ", ".join(missing_columns)
#         )

#     df = raw_data[REQUIRED_RAW_COLUMNS].copy()

#     df["timestamp"] = pd.to_datetime(
#         df["timestamp"], errors="coerce"
#     )
#     df = df.dropna(subset=["timestamp"])

#     if exclude_known_failure_intervals:
#         failure_intervals = [
#             ("2020-04-18 00:00:00", "2020-04-19 00:00:00"),
#             ("2020-05-29 23:30:00", "2020-05-30 06:00:00"),
#             ("2020-06-05 10:00:00", "2020-06-07 14:30:00"),
#             ("2020-07-15 14:30:00", "2020-07-15 19:00:00")
#         ]

#         failure_mask = pd.Series(False, index=df.index)

#         for start_time, end_time in failure_intervals:
#             failure_mask |= (
#                 (df["timestamp"] >= pd.Timestamp(start_time)) &
#                 (df["timestamp"] < pd.Timestamp(end_time))
#             )

#         df = df.loc[~failure_mask].copy()

#     df = df.sort_values("timestamp").reset_index(drop=True)

#     if df.empty:
#         raise ValueError("No valid timestamped sensor readings were found.")

#     if df["timestamp"].duplicated().any():
#         raise ValueError(
#             "Duplicate timestamps were found. The training data had no "
#             "duplicate timestamps, so remove duplicates before processing."
#         )

#     for col in SENSOR_COLS + DIGITAL_COLS:
#         df[col] = pd.to_numeric(df[col], errors="coerce")

#     if df[SENSOR_COLS + DIGITAL_COLS].isna().any().any():
#         missing_counts = df[SENSOR_COLS + DIGITAL_COLS].isna().sum()
#         missing_counts = missing_counts[missing_counts > 0]
#         details = ", ".join(
#             f"{col}: {count}" for col, count in missing_counts.items()
#         )
#         raise ValueError(
#             "Missing or non-numeric raw sensor values were found. "
#             "Clean these values before scoring: " + details
#         )

#     df["Time_Gap"] = df["timestamp"].diff().dt.total_seconds()
#     df["Segment_ID"] = (df["Time_Gap"] > 30).cumsum()

#     df["Segment_Start"] = (
#         df.groupby("Segment_ID")["timestamp"].transform("min")
#     )

#     df["Window_ID"] = (
#         (df["timestamp"] - df["Segment_Start"])
#         .dt.total_seconds()
#         .floordiv(300)
#         .astype(int)
#     )

#     df["Within_Segment_Gap"] = (
#         df.groupby("Segment_ID")["timestamp"]
#         .diff()
#         .dt.total_seconds()
#     )

#     window_summary = df.groupby(KEYS).agg(
#         Observations=("timestamp", "size"),
#         Max_Gap_Seconds=(
#             "timestamp",
#             lambda values: values.sort_values().diff().dt.total_seconds().max()
#         )
#     ).reset_index()

#     first_window = (
#         window_summary.groupby("Segment_ID")["Window_ID"].transform("min")
#     )
#     last_window = (
#         window_summary.groupby("Segment_ID")["Window_ID"].transform("max")
#     )

#     window_summary["Boundary_Window"] = (
#         (window_summary["Window_ID"] == first_window) |
#         (window_summary["Window_ID"] == last_window)
#     )

#     complete_windows = window_summary[
#         (window_summary["Observations"] >= 27) &
#         (window_summary["Max_Gap_Seconds"] <= 15)
#     ][KEYS]

#     internal_gap_summary = (
#         df.groupby(KEYS)["Within_Segment_Gap"].max()
#         .rename("Max_Gap")
#         .reset_index()
#     )

#     short_windows = window_summary[
#         window_summary["Observations"] < 27
#     ].merge(internal_gap_summary, on=KEYS, how="left")

#     good_internal_windows = short_windows[
#         (~short_windows["Boundary_Window"]) &
#         (short_windows["Observations"] >= 24) &
#         (short_windows["Max_Gap"] <= 15)
#     ][KEYS]

#     valid_windows = pd.concat(
#         [complete_windows, good_internal_windows],
#         ignore_index=True
#     ).drop_duplicates()

#     if valid_windows.empty:
#         raise ValueError(
#             "No valid five-minute windows were found. The file may be too "
#             "short, too irregular, or contain large timestamp gaps."
#         )

#     loaded_state = (
#         (df["COMP"] == 0) & (df["DV_eletric"] == 1)
#     ).astype(int)

#     previous_loaded = (
#         loaded_state.groupby(df["Segment_ID"]).shift(1)
#     )
#     previous_mpg = (
#         df.groupby("Segment_ID")["MPG"].shift(1)
#     )
#     previous_lps = (
#         df.groupby("Segment_ID")["LPS"].shift(1)
#     )

#     df["Loaded_Start"] = (
#         (loaded_state == 1) &
#         (previous_loaded == 0) &
#         (df["Within_Segment_Gap"] <= 15)
#     ).astype(int)

#     df["MPG_Activation"] = (
#         (df["MPG"] == 1) &
#         (previous_mpg == 0) &
#         (df["Within_Segment_Gap"] <= 15)
#     ).astype(int)

#     df["LPS_Activation"] = (
#         (df["LPS"] == 1) &
#         (previous_lps == 0) &
#         (df["Within_Segment_Gap"] <= 15)
#     ).astype(int)

#     valid_data = df.merge(valid_windows, on=KEYS, how="inner")

#     sensor_features = (
#         valid_data.groupby(KEYS)[SENSOR_COLS]
#         .agg(["mean", "std", "min", "max"])
#     )
#     sensor_features.columns = [
#         f"{sensor}_{stat}" for sensor, stat in sensor_features.columns
#     ]

#     window_info = valid_data.groupby(KEYS).agg(
#         Window_Start=("timestamp", "min"),
#         Window_End=("timestamp", "max"),
#         Observations=("timestamp", "size")
#     )

#     rolling_data = valid_data.sort_values(
#         ["Segment_ID", "timestamp"]
#     ).copy()

#     rolling_data["Feature_Segment_ID"] = (
#         rolling_data.groupby("Segment_ID")["timestamp"]
#         .diff()
#         .gt(pd.Timedelta(seconds=15))
#         .groupby(rolling_data["Segment_ID"])
#         .cumsum()
#     )

#     rolling_data = rolling_data.set_index("timestamp")

#     rolling_cols = []

#     for sensor in SENSOR_COLS:
#         feature_name = sensor + "_roll_std_10m"
#         rolling_cols.append(feature_name)

#         rolling_data[feature_name] = (
#             rolling_data.groupby(
#                 ["Segment_ID", "Feature_Segment_ID"]
#             )[sensor]
#             .rolling("10min", min_periods=48)
#             .std()
#             .reset_index(level=[0, 1], drop=True)
#         )

#     rolling_features = (
#         rolling_data.groupby(KEYS)
#         .tail(1)[KEYS + rolling_cols]
#         .reset_index(drop=True)
#     )

#     window_features = (
#         window_info.join(sensor_features)
#         .reset_index()
#         .merge(rolling_features, on=KEYS, how="left")
#     )

#     physical_features = (
#         valid_data.groupby(KEYS)
#         .apply(_calculate_window_indicators)
#         .reset_index()
#     )

#     window_features = window_features.merge(
#         physical_features, on=KEYS, how="left"
#     )

#     state_features = valid_data.assign(
#         Loaded_State=(
#             (valid_data["COMP"] == 0) &
#             (valid_data["DV_eletric"] == 1)
#         ).astype(int),
#         State_00=(
#             (valid_data["COMP"] == 0) &
#             (valid_data["DV_eletric"] == 0)
#         ).astype(int),
#         State_11=(
#             (valid_data["COMP"] == 1) &
#             (valid_data["DV_eletric"] == 1)
#         ).astype(int)
#     ).groupby(KEYS).agg(
#         Loaded_Fraction=("Loaded_State", "mean"),
#         State_00_Fraction=("State_00", "mean"),
#         State_11_Fraction=("State_11", "mean")
#     ).reset_index()

#     window_features = window_features.merge(
#         state_features, on=KEYS, how="left"
#     )

#     features = window_features[BASE_FEATURE_COLUMNS].copy()

#     for col in [
#         "Avg_Loaded_Duration_Min",
#         "Pressure_Decay_Rate",
#         "Pressure_Recovery_Rate"
#     ]:
#         features[col + "_Missing"] = features[col].isna().astype(int)

#     features.index = pd.DatetimeIndex(
#         window_features["Window_End"],
#         name="Window_End"
#     )

#     features = features[MODEL_FEATURE_COLUMNS]

#     if features.columns.tolist() != MODEL_FEATURE_COLUMNS:
#         raise ValueError("Generated feature names or order do not match the model.")

#     if features.empty:
#         raise ValueError("Feature engineering produced no usable windows.")

#     return features









import numpy as np
import pandas as pd


SENSOR_COLS = [
    "TP2", "TP3", "H1", "DV_pressure",
    "Reservoirs", "Oil_temperature", "Motor_current"
]

DIGITAL_COLS = ["COMP", "DV_eletric", "MPG", "LPS", "Caudal_impulses"]

REQUIRED_RAW_COLUMNS = ["timestamp"] + SENSOR_COLS + DIGITAL_COLS

BASE_FEATURE_COLUMNS = [
    "TP2_mean", "TP2_std", "TP2_min", "TP2_max",
    "TP3_mean", "TP3_std", "TP3_min", "TP3_max",
    "H1_mean", "H1_std", "H1_min", "H1_max",
    "DV_pressure_mean", "DV_pressure_std", "DV_pressure_min", "DV_pressure_max",
    "Reservoirs_mean", "Reservoirs_std", "Reservoirs_min", "Reservoirs_max",
    "Oil_temperature_mean", "Oil_temperature_std", "Oil_temperature_min", "Oil_temperature_max",
    "Motor_current_mean", "Motor_current_std", "Motor_current_min", "Motor_current_max",
    "TP2_roll_std_10m", "TP3_roll_std_10m", "H1_roll_std_10m",
    "DV_pressure_roll_std_10m", "Reservoirs_roll_std_10m",
    "Motor_current_roll_std_10m", "Oil_temperature_roll_std_10m",
    "Duty_Cycle", "Starts_Per_Hour", "Avg_Loaded_Duration_Min",
    "Pressure_Decay_Rate", "Pressure_Recovery_Rate",
    "High_State_Percentage", "MPG_Activation_Frequency",
    "LPS_Activation_Frequency", "Pressure_Tracking_Error",
    "Loaded_Fraction", "State_00_Fraction", "State_11_Fraction"
]

MISSING_FEATURE_COLUMNS = [
    "Avg_Loaded_Duration_Min_Missing",
    "Pressure_Decay_Rate_Missing",
    "Pressure_Recovery_Rate_Missing"
]

MODEL_FEATURE_COLUMNS = BASE_FEATURE_COLUMNS + MISSING_FEATURE_COLUMNS
KEYS = ["Segment_ID", "Window_ID"]


def _mean_true_run_slope(data, state_mask, x_minutes, negative=False):
    """Mean linear slope across contiguous True-state runs in each window."""

    if not state_mask.any():
        return pd.Series(
            dtype="float64",
            index=pd.MultiIndex.from_arrays([[], []], names=KEYS)
        )

    segment_ids = data["Segment_ID"]
    window_ids = data["Window_ID"]
    state_groups = [segment_ids, window_ids]

    previous_state = state_mask.groupby(
        state_groups, sort=False
    ).shift()

    state_run = (
        state_mask.ne(previous_state)
        .groupby(state_groups, sort=False)
        .cumsum()
    )

    positions = np.flatnonzero(state_mask.to_numpy())

    selected = pd.DataFrame({
        "Segment_ID": segment_ids.to_numpy()[positions],
        "Window_ID": window_ids.to_numpy()[positions],
        "Run_ID": state_run.to_numpy()[positions],
        "X": x_minutes.to_numpy()[positions],
        "Y": data["Reservoirs"].to_numpy()[positions]
    })

    selected["XY"] = selected["X"] * selected["Y"]
    selected["X2"] = selected["X"] * selected["X"]

    run_stats = selected.groupby(
        KEYS + ["Run_ID"],
        sort=False,
        observed=True
    ).agg(
        N=("Y", "size"),
        Sum_X=("X", "sum"),
        Sum_Y=("Y", "sum"),
        Sum_XY=("XY", "sum"),
        Sum_X2=("X2", "sum")
    )

    denominator = (
        run_stats["N"] * run_stats["Sum_X2"]
        - run_stats["Sum_X"] ** 2
    )

    valid = (run_stats["N"] >= 2) & (denominator > 0)

    if not valid.any():
        return pd.Series(
            dtype="float64",
            index=pd.MultiIndex.from_arrays([[], []], names=KEYS)
        )

    slopes = (
        run_stats.loc[valid, "N"] * run_stats.loc[valid, "Sum_XY"]
        - run_stats.loc[valid, "Sum_X"] * run_stats.loc[valid, "Sum_Y"]
    ) / denominator.loc[valid]

    if negative:
        slopes = -slopes

    return slopes.groupby(level=KEYS, sort=False).mean()


def _calculate_physical_features(valid_data, window_info):

    grouped = valid_data.groupby(
        KEYS,
        sort=False,
        observed=True
    )

    groupers = [
        valid_data["Segment_ID"],
        valid_data["Window_ID"]
    ]

    # Duty cycle

    next_timestamp = grouped["timestamp"].shift(-1)

    duration = (
        next_timestamp - valid_data["timestamp"]
    ).dt.total_seconds().clip(upper=30)

    median_duration = duration.groupby(
        groupers,
        sort=False
    ).transform("median")

    duration = duration.fillna(median_duration)

    total_time = duration.groupby(
        groupers,
        sort=False
    ).sum()

    loaded_state = (
        (valid_data["COMP"] == 0)
        & (valid_data["DV_eletric"] == 1)
    )

    loaded_time = duration.where(
        loaded_state, 0
    ).groupby(groupers, sort=False).sum()

    duty_cycle = (
        loaded_time / total_time.where(total_time > 0)
    ) * 100

    # Average loaded duration

    loaded_int = loaded_state.astype("int8")

    previous_loaded = loaded_int.groupby(
        groupers,
        sort=False
    ).shift()

    loaded_run = (
        loaded_int.ne(previous_loaded)
        .groupby(groupers, sort=False)
        .cumsum()
    )

    loaded_rows = valid_data.loc[
        loaded_state,
        KEYS + ["timestamp"]
    ].copy()

    loaded_rows["Run_ID"] = loaded_run.loc[
        loaded_state
    ].to_numpy()

    loaded_cycles = loaded_rows.groupby(
        KEYS + ["Run_ID"],
        sort=False,
        observed=True
    )["timestamp"].agg(["min", "max"])

    loaded_cycle_minutes = (
        loaded_cycles["max"] - loaded_cycles["min"]
    ).dt.total_seconds()

    avg_loaded_duration = (
        loaded_cycle_minutes.groupby(
            level=KEYS,
            sort=False
        ).mean() / 60
    )

    # Pressure decay and recovery rates

    window_start = grouped["timestamp"].transform("min")

    x_minutes = (
        (valid_data["timestamp"] - window_start)
        .dt.total_seconds() / 60
    )

    offload_state = (
        (valid_data["COMP"] == 1)
        & (valid_data["DV_eletric"] == 0)
    )

    pressure_decay = _mean_true_run_slope(
        valid_data,
        offload_state,
        x_minutes,
        negative=True
    )

    pressure_recovery = _mean_true_run_slope(
        valid_data,
        loaded_state,
        x_minutes,
        negative=False
    )

    duration_hours = (
        window_info["Window_End"] - window_info["Window_Start"]
    ).dt.total_seconds() / 3600

    loaded_starts = grouped["Loaded_Start"].sum()
    mpg_activations = grouped["MPG_Activation"].sum()
    lps_activations = grouped["LPS_Activation"].sum()

    indicators = pd.DataFrame(index=window_info.index)

    indicators["Duty_Cycle"] = duty_cycle

    indicators["Starts_Per_Hour"] = (
        loaded_starts / duration_hours.where(duration_hours > 0)
    )

    indicators["Avg_Loaded_Duration_Min"] = avg_loaded_duration

    indicators["Pressure_Decay_Rate"] = pressure_decay
    indicators["Pressure_Recovery_Rate"] = pressure_recovery

    indicators["High_State_Percentage"] = (
        valid_data["Caudal_impulses"]
        .eq(1)
        .astype("int8")
        .groupby(groupers, sort=False)
        .mean() * 100
    )

    indicators["MPG_Activation_Frequency"] = (
        mpg_activations / duration_hours.where(duration_hours > 0)
    )

    indicators["LPS_Activation_Frequency"] = (
        lps_activations / duration_hours.where(duration_hours > 0)
    )

    indicators["Pressure_Tracking_Error"] = (
        (valid_data["TP3"] - valid_data["Reservoirs"])
        .abs()
        .groupby(groupers, sort=False)
        .mean()
    )

    indicators["Loaded_Fraction"] = (
        loaded_state.astype("int8")
        .groupby(groupers, sort=False)
        .mean()
    )

    state_00 = (
        (valid_data["COMP"] == 0)
        & (valid_data["DV_eletric"] == 0)
    )

    state_11 = (
        (valid_data["COMP"] == 1)
        & (valid_data["DV_eletric"] == 1)
    )

    indicators["State_00_Fraction"] = (
        state_00.astype("int8")
        .groupby(groupers, sort=False)
        .mean()
    )

    indicators["State_11_Fraction"] = (
        state_11.astype("int8")
        .groupby(groupers, sort=False)
        .mean()
    )

    return indicators


def build_features(
    raw_data,
    exclude_known_failure_intervals=False,
    copy_input=True
):
    """
    Create the exact 50 model inputs from raw MetroPT-3 sensor readings.

    copy_input=True preserves the input dataframe.

    Set copy_input=False in the Streamlit upload path to reuse the loaded
    dataframe and release its raw columns as soon as the valid-window
    subset has been made.

    Returns one row per valid five-minute window, indexed by Window_End.
    """

    missing_columns = [
        col for col in REQUIRED_RAW_COLUMNS
        if col not in raw_data.columns
    ]

    if missing_columns:
        raise ValueError(
            "The uploaded CSV is missing required columns: "
            + ", ".join(missing_columns)
        )

    if copy_input:
        df = raw_data[REQUIRED_RAW_COLUMNS].copy()
    else:
        df = raw_data

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce"
    )

    df.dropna(subset=["timestamp"], inplace=True)

    if exclude_known_failure_intervals:

        failure_intervals = [
            ("2020-04-18 00:00:00", "2020-04-19 00:00:00"),
            ("2020-05-29 23:30:00", "2020-05-30 06:00:00"),
            ("2020-06-05 10:00:00", "2020-06-07 14:30:00"),
            ("2020-07-15 14:30:00", "2020-07-15 19:00:00")
        ]

        failure_mask = pd.Series(False, index=df.index)

        for start_time, end_time in failure_intervals:
            failure_mask |= (
                (df["timestamp"] >= pd.Timestamp(start_time))
                & (df["timestamp"] < pd.Timestamp(end_time))
            )

        df.drop(
            index=df.index[failure_mask],
            inplace=True
        )

    df.sort_values("timestamp", inplace=True)
    df.reset_index(drop=True, inplace=True)

    if df.empty:
        raise ValueError(
            "No valid timestamped sensor readings were found."
        )

    if df["timestamp"].duplicated().any():
        raise ValueError(
            "Duplicate timestamps were found. The training data had no "
            "duplicate timestamps, so remove duplicates before processing."
        )

    numeric_columns = SENSOR_COLS + DIGITAL_COLS

    for col in numeric_columns:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

        if df[col].isna().any():
            raise ValueError(
                f"Missing or non-numeric raw sensor values were found "
                f"in column: {col}. Clean these values before scoring."
            )

    # Segment and five-minute window IDs

    df["Time_Gap"] = (
        df["timestamp"].diff().dt.total_seconds()
    )

    df["Segment_ID"] = (
        df["Time_Gap"] > 30
    ).cumsum()

    df["Segment_Start"] = (
        df.groupby("Segment_ID", sort=False)["timestamp"]
        .transform("first")
    )

    df["Window_ID"] = (
        (df["timestamp"] - df["Segment_Start"])
        .dt.total_seconds()
        .floordiv(300)
        .astype("int64")
    )

    df["Within_Segment_Gap"] = (
        df.groupby("Segment_ID", sort=False)["timestamp"]
        .diff()
        .dt.total_seconds()
    )

    df["Within_Window_Gap"] = (
        df.groupby(KEYS, sort=False)["timestamp"]
        .diff()
        .dt.total_seconds()
    )

    window_summary = df.groupby(
        KEYS,
        sort=False,
        observed=True
    ).agg(
        Observations=("timestamp", "size"),
        Max_Gap_Seconds=("Within_Window_Gap", "max"),
        Max_Segment_Gap=("Within_Segment_Gap", "max")
    ).reset_index()

    first_window = (
        window_summary.groupby("Segment_ID", sort=False)["Window_ID"]
        .transform("min")
    )

    last_window = (
        window_summary.groupby("Segment_ID", sort=False)["Window_ID"]
        .transform("max")
    )

    boundary_window = (
        window_summary["Window_ID"].eq(first_window)
        | window_summary["Window_ID"].eq(last_window)
    )

    complete_windows = (
        (window_summary["Observations"] >= 27)
        & (window_summary["Max_Gap_Seconds"] <= 15)
    )

    good_internal_windows = (
        (window_summary["Observations"] < 27)
        & (~boundary_window)
        & (window_summary["Observations"] >= 24)
        & (window_summary["Max_Segment_Gap"] <= 15)
    )

    valid_summary = window_summary.loc[
        complete_windows | good_internal_windows,
        KEYS
    ]

    if valid_summary.empty:
        raise ValueError(
            "No valid five-minute windows were found. The file may be too "
            "short, too irregular, or contain large timestamp gaps."
        )

    # Activation flags are computed across continuous segments.

    loaded_state = (
        (df["COMP"] == 0)
        & (df["DV_eletric"] == 1)
    ).astype("int8")

    previous_loaded = loaded_state.groupby(
        df["Segment_ID"],
        sort=False
    ).shift(1)

    previous_mpg = (
        df.groupby("Segment_ID", sort=False)["MPG"].shift(1)
    )

    previous_lps = (
        df.groupby("Segment_ID", sort=False)["LPS"].shift(1)
    )

    df["Loaded_Start"] = (
        (loaded_state == 1)
        & (previous_loaded == 0)
        & (df["Within_Segment_Gap"] <= 15)
    ).astype("int8")

    df["MPG_Activation"] = (
        (df["MPG"] == 1)
        & (previous_mpg == 0)
        & (df["Within_Segment_Gap"] <= 15)
    ).astype("int8")

    df["LPS_Activation"] = (
        (df["LPS"] == 1)
        & (previous_lps == 0)
        & (df["Within_Segment_Gap"] <= 15)
    ).astype("int8")

    # Keep only rows belonging to valid five-minute windows.

    row_keys = pd.MultiIndex.from_arrays(
        [df["Segment_ID"], df["Window_ID"]],
        names=KEYS
    )

    valid_keys = pd.MultiIndex.from_frame(
        valid_summary,
        names=KEYS
    )

    valid_mask = row_keys.isin(valid_keys)

    valid_columns = REQUIRED_RAW_COLUMNS + KEYS + [
        "Within_Segment_Gap",
        "Loaded_Start",
        "MPG_Activation",
        "LPS_Activation"
    ]

    valid_data = df.loc[
        valid_mask,
        valid_columns
    ].copy()

    # Release the full raw dataframe before rolling calculations.

    if not copy_input:
        df.drop(columns=list(df.columns), inplace=True)

    del df
    del row_keys
    del valid_keys
    del valid_mask
    del window_summary
    del valid_summary

    valid_data.sort_values(
        ["Segment_ID", "timestamp"],
        inplace=True
    )

    valid_data.reset_index(drop=True, inplace=True)

    grouped = valid_data.groupby(
        KEYS,
        sort=False,
        observed=True
    )

    window_info = grouped["timestamp"].agg(
        Window_Start="min",
        Window_End="max",
        Observations="size"
    )

    sensor_features = grouped[SENSOR_COLS].agg(
        ["mean", "std", "min", "max"]
    )

    sensor_features.columns = [
        f"{sensor}_{stat}"
        for sensor, stat in sensor_features.columns
    ]

    # Rolling standard deviation, one sensor at a time.

    feature_gap = (
        valid_data.groupby("Segment_ID", sort=False)["timestamp"]
        .diff()
        .gt(pd.Timedelta(seconds=15))
    )

    valid_data["Feature_Segment_ID"] = (
        feature_gap.groupby(
            valid_data["Segment_ID"],
            sort=False
        ).cumsum().to_numpy()
    )

    valid_data.set_index(
        "timestamp",
        drop=False,
        inplace=True
    )

    window_index = pd.MultiIndex.from_arrays(
        [
            valid_data["Segment_ID"].to_numpy(),
            valid_data["Window_ID"].to_numpy()
        ],
        names=KEYS
    )

    last_positions = np.flatnonzero(
        ~window_index.duplicated(keep="last")
    )

    rolling_values = np.empty(
        (len(last_positions), len(SENSOR_COLS)),
        dtype="float64"
    )

    for position, sensor in enumerate(SENSOR_COLS):

        rolling_series = (
            valid_data.groupby(
                ["Segment_ID", "Feature_Segment_ID"],
                sort=False
            )[sensor]
            .rolling("10min", min_periods=48)
            .std()
        )

        rolling_series.index = (
            rolling_series.index.droplevel([0, 1])
        )

        rolling_series = rolling_series.reindex(
            valid_data.index
        )

        rolling_values[:, position] = (
            rolling_series.iloc[last_positions].to_numpy()
        )

        del rolling_series

    rolling_columns = [
        sensor + "_roll_std_10m"
        for sensor in SENSOR_COLS
    ]

    rolling_features = pd.DataFrame(
        rolling_values,
        index=window_index[last_positions],
        columns=rolling_columns
    )

    del rolling_values
    del window_index
    del last_positions

    physical_features = _calculate_physical_features(
        valid_data,
        window_info
    )

    features = (
        window_info
        .join(sensor_features)
        .join(rolling_features)
        .join(physical_features)
    )

    # Missingness indicators retain their original meaning.

    for col in [
        "Avg_Loaded_Duration_Min",
        "Pressure_Decay_Rate",
        "Pressure_Recovery_Rate"
    ]:

        features[col + "_Missing"] = (
            features[col].isna().astype("int8")
        )

    features = features[MODEL_FEATURE_COLUMNS]

    features.index = pd.DatetimeIndex(
        window_info["Window_End"],
        name="Window_End"
    )

    if features.columns.tolist() != MODEL_FEATURE_COLUMNS:
        raise ValueError(
            "Generated feature names or order do not match the model."
        )

    if features.empty:
        raise ValueError(
            "Feature engineering produced no usable windows."
        )

    return features