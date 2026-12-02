"""Read-only IsolationForest anomaly detection for UniData Guardian."""
from __future__ import annotations

import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

KEY_COLUMNS = {
    "students": "student_id",
    "courses": "course_id",
    "enrolments": "enrolment_id",
}


def detect_ml_anomalies(
    dataframe: pd.DataFrame,
    dataset_name: str,
    contamination: float = 0.10,
    random_state: int = 42,
) -> tuple[pd.DataFrame, str]:
    """Detect potential multivariate numeric anomalies without changing input data."""
    output_columns = [
        "dataset",
        "record_key",
        "anomaly_score",
        "model",
        "review_note",
    ]

    if dataframe.empty:
        return pd.DataFrame(columns=output_columns), "Dataset is empty; ML detection was skipped."

    # Convert numeric-looking fields and exclude identifier-like columns.
    features = {}
    for column in dataframe.columns:
        name = str(column).strip().lower()
        if name == "id" or name.endswith("_id") or name in {"student_id", "course_id", "enrolment_id"}:
            continue

        values = pd.to_numeric(dataframe[column], errors="coerce")
        if values.notna().sum() >= 2 and values.nunique(dropna=True) > 1:
            features[column] = values

    if not features:
        return pd.DataFrame(columns=output_columns), (
            "No suitable varying numeric features were found; ML detection was skipped."
        )

    if len(dataframe) < 5:
        return pd.DataFrame(columns=output_columns), (
            "At least 5 records are required; ML detection was skipped for this small dataset."
        )

    X = pd.DataFrame(features, index=dataframe.index)
    X = X.replace([float("inf"), float("-inf")], pd.NA)

    # Remove columns that became entirely missing after numeric conversion.
    X = X.dropna(axis=1, how="all")
    if X.empty:
        return pd.DataFrame(columns=output_columns), (
            "No usable numeric values remained; ML detection was skipped."
        )

    model = make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        IsolationForest(
            n_estimators=100,
            contamination=contamination,
            random_state=random_state,
        ),
    )

    try:
        predictions = model.fit_predict(X)
        scores = model.decision_function(X)
    except (ValueError, TypeError) as exc:
        return pd.DataFrame(columns=output_columns), (
            f"ML detection could not run on these data: {exc}"
        )

    key_column = KEY_COLUMNS.get(dataset_name)
    if key_column and key_column in dataframe.columns:
        record_keys = dataframe[key_column].astype(str)
    else:
        record_keys = pd.Series(dataframe.index.astype(str), index=dataframe.index)

    result = pd.DataFrame({
        "dataset": dataset_name,
        "record_key": record_keys,
        "anomaly_score": scores,
        "model": "IsolationForest",
        "review_note": (
            "Potential multivariate anomaly; investigate context before taking action."
        ),
    }, index=dataframe.index)

    result = result.loc[predictions == -1].copy()
    result["anomaly_score"] = result["anomaly_score"].round(6)
    result = result.sort_values("anomaly_score", ascending=True)

    return result[output_columns].reset_index(drop=True), (
        f"IsolationForest analysed {len(dataframe)} records using "
        f"{len(X.columns)} numeric feature(s). Results are review signals, not confirmed errors."
    )