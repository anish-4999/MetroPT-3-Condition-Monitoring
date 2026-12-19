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


def _calculate_duty_cycle(data):
    data = data.sort_values("timestamp").copy()

    data["duration"] = (
        data["timestamp"].shift(-1) - data["timestamp"]
    ).dt.total_seconds()

    data["duration"] = data["duration"].clip(upper=30)
    data["duration"] = data["duration"].fillna(data["duration"].median())

    loaded = (data["COMP"] == 0) & (data["DV_eletric"] == 1)

    loaded_time = data.loc[loaded, "duration"].sum()
    total_time = data["duration"].sum()

    if total_time <= 0:
        return np.nan

    return (loaded_time / total_time) * 100


def _calculate_avg_loaded_duration(data):
    data = data.sort_values("timestamp").copy()

    loaded = (data["COMP"] == 0) & (data["DV_eletric"] == 1)
    groups = (loaded != loaded.shift()).cumsum()

    loaded_data = data[loaded].copy()
    if loaded_data.empty:
        return np.nan

    loaded_data["group"] = groups.loc[loaded_data.index]

    cycle_durations = (
        loaded_data.groupby("group")["timestamp"]
        .agg(["min", "max"])
    )

    durations = (
        cycle_durations["max"] - cycle_durations["min"]
    ).dt.total_seconds()

    if durations.empty:
        return np.nan

    return durations.mean() / 60


def _calculate_pressure_rate(data, state_mask, negative_slope):
    data = data.sort_values("timestamp").copy()
    data["state"] = state_mask.astype(bool)

    data["group"] = (
        data["state"] != data["state"].shift()
    ).cumsum()

    rates = []

    for group_id in data["group"].unique():
        cycle = data[
            (data["group"] == group_id) &
            (data["state"])
        ]

        if len(cycle) < 2:
            continue

        time_minutes = (
            cycle["timestamp"] - cycle["timestamp"].iloc[0]
        ).dt.total_seconds() / 60

        pressure = cycle["Reservoirs"]

        slope = np.polyfit(time_minutes, pressure, 1)[0]
        rates.append(-slope if negative_slope else slope)

    if not rates:
        return np.nan

    return float(np.mean(rates))


def _calculate_window_indicators(data):
    data = data.sort_values("timestamp").copy()

    duration_hours = (
        (data["timestamp"].max() - data["timestamp"].min())
        .total_seconds() / 3600
    )

    loaded = (data["COMP"] == 0) & (data["DV_eletric"] == 1)
    offload = (data["COMP"] == 1) & (data["DV_eletric"] == 0)

    if duration_hours <= 0:
        starts_per_hour = np.nan
        mpg_frequency = np.nan
        lps_frequency = np.nan
    else:
        starts_per_hour = data["Loaded_Start"].sum() / duration_hours
        mpg_frequency = data["MPG_Activation"].sum() / duration_hours
        lps_frequency = data["LPS_Activation"].sum() / duration_hours

    return pd.Series({
        "Duty_Cycle": _calculate_duty_cycle(data),
        "Starts_Per_Hour": starts_per_hour,
        "Avg_Loaded_Duration_Min": _calculate_avg_loaded_duration(data),
        "Pressure_Decay_Rate": _calculate_pressure_rate(
            data, offload, negative_slope=True
        ),
        "Pressure_Recovery_Rate": _calculate_pressure_rate(
            data, loaded, negative_slope=False
        ),
        "High_State_Percentage": (
            (data["Caudal_impulses"] == 1).sum() / len(data)
        ) * 100,
        "MPG_Activation_Frequency": mpg_frequency,
        "LPS_Activation_Frequency": lps_frequency,
        "Pressure_Tracking_Error": (
            data["TP3"] - data["Reservoirs"]
        ).abs().mean()
    })


def build_features(raw_data, exclude_known_failure_intervals=False):
    """
    Convert raw MetroPT-3 sensor readings into the exact 50 model inputs.

    By default, all uploaded readings are retained, including any failure
    periods. Set exclude_known_failure_intervals=True only when reproducing
    the historical training-data preparation from the original notebook.

    Returns one row per valid five-minute window, indexed by Window_End.
    The timestamp index is metadata for chronological ordering and persistence;
    it is not included among the 50 model features.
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

    df = raw_data[REQUIRED_RAW_COLUMNS].copy()

    df["timestamp"] = pd.to_datetime(
        df["timestamp"], errors="coerce"
    )
    df = df.dropna(subset=["timestamp"])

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
                (df["timestamp"] >= pd.Timestamp(start_time)) &
                (df["timestamp"] < pd.Timestamp(end_time))
            )

        df = df.loc[~failure_mask].copy()

    df = df.sort_values("timestamp").reset_index(drop=True)

    if df.empty:
        raise ValueError("No valid timestamped sensor readings were found.")

    if df["timestamp"].duplicated().any():
        raise ValueError(
            "Duplicate timestamps were found. The training data had no "
            "duplicate timestamps, so remove duplicates before processing."
        )

    for col in SENSOR_COLS + DIGITAL_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    if df[SENSOR_COLS + DIGITAL_COLS].isna().any().any():
        missing_counts = df[SENSOR_COLS + DIGITAL_COLS].isna().sum()
        missing_counts = missing_counts[missing_counts > 0]
        details = ", ".join(
            f"{col}: {count}" for col, count in missing_counts.items()
        )
        raise ValueError(
            "Missing or non-numeric raw sensor values were found. "
            "Clean these values before scoring: " + details
        )

    df["Time_Gap"] = df["timestamp"].diff().dt.total_seconds()
    df["Segment_ID"] = (df["Time_Gap"] > 30).cumsum()

    df["Segment_Start"] = (
        df.groupby("Segment_ID")["timestamp"].transform("min")
    )

    df["Window_ID"] = (
        (df["timestamp"] - df["Segment_Start"])
        .dt.total_seconds()
        .floordiv(300)
        .astype(int)
    )

    df["Within_Segment_Gap"] = (
        df.groupby("Segment_ID")["timestamp"]
        .diff()
        .dt.total_seconds()
    )

    window_summary = df.groupby(KEYS).agg(
        Observations=("timestamp", "size"),
        Max_Gap_Seconds=(
            "timestamp",
            lambda values: values.sort_values().diff().dt.total_seconds().max()
        )
    ).reset_index()

    first_window = (
        window_summary.groupby("Segment_ID")["Window_ID"].transform("min")
    )
    last_window = (
        window_summary.groupby("Segment_ID")["Window_ID"].transform("max")
    )

    window_summary["Boundary_Window"] = (
        (window_summary["Window_ID"] == first_window) |
        (window_summary["Window_ID"] == last_window)
    )

    complete_windows = window_summary[
        (window_summary["Observations"] >= 27) &
        (window_summary["Max_Gap_Seconds"] <= 15)
    ][KEYS]

    internal_gap_summary = (
        df.groupby(KEYS)["Within_Segment_Gap"].max()
        .rename("Max_Gap")
        .reset_index()
    )

    short_windows = window_summary[
        window_summary["Observations"] < 27
    ].merge(internal_gap_summary, on=KEYS, how="left")

    good_internal_windows = short_windows[
        (~short_windows["Boundary_Window"]) &
        (short_windows["Observations"] >= 24) &
        (short_windows["Max_Gap"] <= 15)
    ][KEYS]

    valid_windows = pd.concat(
        [complete_windows, good_internal_windows],
        ignore_index=True
    ).drop_duplicates()

    if valid_windows.empty:
        raise ValueError(
            "No valid five-minute windows were found. The file may be too "
            "short, too irregular, or contain large timestamp gaps."
        )

    loaded_state = (
        (df["COMP"] == 0) & (df["DV_eletric"] == 1)
    ).astype(int)

    previous_loaded = (
        loaded_state.groupby(df["Segment_ID"]).shift(1)
    )
    previous_mpg = (
        df.groupby("Segment_ID")["MPG"].shift(1)
    )
    previous_lps = (
        df.groupby("Segment_ID")["LPS"].shift(1)
    )

    df["Loaded_Start"] = (
        (loaded_state == 1) &
        (previous_loaded == 0) &
        (df["Within_Segment_Gap"] <= 15)
    ).astype(int)

    df["MPG_Activation"] = (
        (df["MPG"] == 1) &
        (previous_mpg == 0) &
        (df["Within_Segment_Gap"] <= 15)
    ).astype(int)

    df["LPS_Activation"] = (
        (df["LPS"] == 1) &
        (previous_lps == 0) &
        (df["Within_Segment_Gap"] <= 15)
    ).astype(int)

    valid_data = df.merge(valid_windows, on=KEYS, how="inner")

    sensor_features = (
        valid_data.groupby(KEYS)[SENSOR_COLS]
        .agg(["mean", "std", "min", "max"])
    )
    sensor_features.columns = [
        f"{sensor}_{stat}" for sensor, stat in sensor_features.columns
    ]

    window_info = valid_data.groupby(KEYS).agg(
        Window_Start=("timestamp", "min"),
        Window_End=("timestamp", "max"),
        Observations=("timestamp", "size")
    )

    rolling_data = valid_data.sort_values(
        ["Segment_ID", "timestamp"]
    ).copy()

    rolling_data["Feature_Segment_ID"] = (
        rolling_data.groupby("Segment_ID")["timestamp"]
        .diff()
        .gt(pd.Timedelta(seconds=15))
        .groupby(rolling_data["Segment_ID"])
        .cumsum()
    )

    rolling_data = rolling_data.set_index("timestamp")

    rolling_cols = []

    for sensor in SENSOR_COLS:
        feature_name = sensor + "_roll_std_10m"
        rolling_cols.append(feature_name)

        rolling_data[feature_name] = (
            rolling_data.groupby(
                ["Segment_ID", "Feature_Segment_ID"]
            )[sensor]
            .rolling("10min", min_periods=48)
            .std()
            .reset_index(level=[0, 1], drop=True)
        )

    rolling_features = (
        rolling_data.groupby(KEYS)
        .tail(1)[KEYS + rolling_cols]
        .reset_index(drop=True)
    )

    window_features = (
        window_info.join(sensor_features)
        .reset_index()
        .merge(rolling_features, on=KEYS, how="left")
    )

    physical_features = (
        valid_data.groupby(KEYS)
        .apply(_calculate_window_indicators)
        .reset_index()
    )

    window_features = window_features.merge(
        physical_features, on=KEYS, how="left"
    )

    state_features = valid_data.assign(
        Loaded_State=(
            (valid_data["COMP"] == 0) &
            (valid_data["DV_eletric"] == 1)
        ).astype(int),
        State_00=(
            (valid_data["COMP"] == 0) &
            (valid_data["DV_eletric"] == 0)
        ).astype(int),
        State_11=(
            (valid_data["COMP"] == 1) &
            (valid_data["DV_eletric"] == 1)
        ).astype(int)
    ).groupby(KEYS).agg(
        Loaded_Fraction=("Loaded_State", "mean"),
        State_00_Fraction=("State_00", "mean"),
        State_11_Fraction=("State_11", "mean")
    ).reset_index()

    window_features = window_features.merge(
        state_features, on=KEYS, how="left"
    )

    features = window_features[BASE_FEATURE_COLUMNS].copy()

    for col in [
        "Avg_Loaded_Duration_Min",
        "Pressure_Decay_Rate",
        "Pressure_Recovery_Rate"
    ]:
        features[col + "_Missing"] = features[col].isna().astype(int)

    features.index = pd.DatetimeIndex(
        window_features["Window_End"],
        name="Window_End"
    )

    features = features[MODEL_FEATURE_COLUMNS]

    if features.columns.tolist() != MODEL_FEATURE_COLUMNS:
        raise ValueError("Generated feature names or order do not match the model.")

    if features.empty:
        raise ValueError("Feature engineering produced no usable windows.")

    return features
