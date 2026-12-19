import numpy as np
import pandas as pd


def predict_hybrid(new_features, bundle):
    """Generate anomaly scores and hybrid warnings from engineered windows."""
    required_bundle_keys = [
        "autoencoder",
        "scaler_ae",
        "center",
        "scale",
        "robust_threshold",
        "ae_threshold",
        "feature_columns",
        "imputation_medians",
        "persistence_count",
        "persistence_window_minutes",
    ]

    missing_bundle_keys = [
        key for key in required_bundle_keys if key not in bundle
    ]
    if missing_bundle_keys:
        raise ValueError(
            "Model bundle is missing required components: "
            + ", ".join(missing_bundle_keys)
        )

    if not isinstance(new_features, pd.DataFrame):
        raise TypeError("new_features must be a pandas DataFrame.")

    if not isinstance(new_features.index, pd.DatetimeIndex):
        raise ValueError("Feature rows must have a DatetimeIndex of window-end times.")

    if new_features.empty:
        raise ValueError("No valid feature windows were supplied.")

    feature_columns = bundle["feature_columns"]
    missing_columns = [
        col for col in feature_columns if col not in new_features.columns
    ]
    if missing_columns:
        raise ValueError(
            "Generated features do not match the saved model. Missing: "
            + ", ".join(missing_columns)
        )

    X = new_features.loc[:, feature_columns].copy()
    X = X.replace([np.inf, -np.inf], np.nan)
    X = X.sort_index()

    if X.index.has_duplicates:
        raise ValueError("Duplicate window-end timestamps were found.")

    X = X.fillna(bundle["imputation_medians"])

    deviations = (X - bundle["center"]).abs().div(bundle["scale"])
    deviations = np.log1p(deviations)
    robust_score = deviations.apply(
        lambda row: row.nlargest(5).mean(), axis=1
    )

    robust_anomaly = (
        robust_score > bundle["robust_threshold"]
    ).astype(int)

    X_scaled = bundle["scaler_ae"].transform(X)
    reconstructed = bundle["autoencoder"].predict(X_scaled)
    ae_error = np.mean((X_scaled - reconstructed) ** 2, axis=1)

    ae_anomaly = (
        ae_error > bundle["ae_threshold"]
    ).astype(int)
    ae_anomaly = pd.Series(ae_anomaly, index=X.index)

    window = f"{int(bundle['persistence_window_minutes'])}min"
    count = int(bundle["persistence_count"])

    robust_rule_b = (
        robust_anomaly.rolling(window, min_periods=1).sum() >= count
    )
    ae_rule_b = (
        ae_anomaly.rolling(window, min_periods=1).sum() >= count
    )

    results = pd.DataFrame(index=X.index)
    results["Robust_Score"] = robust_score
    results["AE_Error"] = ae_error
    results["Robust_Anomaly"] = robust_anomaly
    results["AE_Anomaly"] = ae_anomaly
    results["Robust_Rule_B"] = robust_rule_b.astype(int)
    results["AE_Rule_B"] = ae_rule_b.astype(int)
    results["Hybrid_Warning"] = (
        results["Robust_Rule_B"] | results["AE_Rule_B"]
    ).astype(int)

    return results
