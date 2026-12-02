"""Explainable statistical profiling and anomaly signals for UniData Guardian.

This module is deliberately read-only. It does not train a machine-learning model,
change source records, or claim that statistical outliers are confirmed errors.
"""
from __future__ import annotations

import math
import re
from typing import Any

import pandas as pd

DATASET_KEYS = {
    "students": "student_id",
    "courses": "course_id",
    "enrolments": "enrolment_id",
}


def _safe_number(value: Any):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError):
        return None


def profile_numeric_columns(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Return descriptive statistics and Tukey IQR bounds for numeric columns."""
    rows = []
    for column in dataframe.columns:
        values = pd.to_numeric(dataframe[column], errors="coerce").dropna()
        # Do not treat columns with no numeric values as numeric profiles.
        if values.empty:
            continue
        q1 = float(values.quantile(0.25))
        median = float(values.median())
        q3 = float(values.quantile(0.75))
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers = int(((values < lower) | (values > upper)).sum())
        rows.append({
            "column": column,
            "valid_values": int(values.size),
            "missing_or_non_numeric": int(len(dataframe) - values.size),
            "mean": float(values.mean()),
            "median": median,
            "standard_deviation": float(values.std(ddof=1)) if values.size > 1 else 0.0,
            "minimum": float(values.min()),
            "q1": q1,
            "q3": q3,
            "maximum": float(values.max()),
            "iqr": float(iqr),
            "lower_iqr_bound": float(lower),
            "upper_iqr_bound": float(upper),
            "potential_outliers": outliers,
        })
    return pd.DataFrame(rows)


def profile_categorical_columns(dataframe: pd.DataFrame, max_categories: int = 5) -> pd.DataFrame:
    """Summarise text/category columns using cardinality and dominant frequency."""
    rows = []
    for column in dataframe.columns:
        series = dataframe[column]
        if pd.api.types.is_numeric_dtype(series):
            continue
        values = series.dropna().astype(str).str.strip()
        values = values[values.ne("")]
        if values.empty:
            continue
        counts = values.value_counts()
        total = int(counts.sum())
        probabilities = counts / total
        entropy = float(-(probabilities * probabilities.map(math.log2)).sum())
        rows.append({
            "column": column,
            "valid_values": total,
            "missing_or_blank": int(len(dataframe) - total),
            "unique_values": int(counts.size),
            "unique_ratio": round(float(counts.size / total), 4),
            "dominant_value": str(counts.index[0]),
            "dominant_value_count": int(counts.iloc[0]),
            "dominant_value_percent": round(float(counts.iloc[0] / total * 100), 2),
            "entropy_bits": round(entropy, 4),
            "most_common_values": ", ".join(f"{k} ({v})" for k, v in counts.head(max_categories).items()),
        })
    return pd.DataFrame(rows)


def detect_anomaly_signals(
    dataframe: pd.DataFrame,
    dataset_name: str,
    student_ids=None,
    course_ids=None,
) -> pd.DataFrame:
    """Return explainable record-level signals; signals require human review."""
    records = []
    key_column = DATASET_KEYS.get(dataset_name)

    def add(mask, column, signal, explanation):
        if column not in dataframe.columns:
            return
        for index in dataframe.index[mask]:
            key = dataframe.at[index, key_column] if key_column and key_column in dataframe else index
            records.append({
                "dataset": dataset_name,
                "record_key": str(key),
                "column": column,
                "observed_value": str(dataframe.at[index, column]),
                "signal": signal,
                "explanation": explanation,
            })

    # Completeness and duplicate-key signals.
    for column in dataframe.columns:
        missing_mask = dataframe[column].isna() | dataframe[column].astype(str).str.strip().eq("")
        add(missing_mask, column, "Missing or blank value", "The field is empty and may require review.")
    if key_column and key_column in dataframe.columns:
        duplicate_mask = dataframe[key_column].notna() & dataframe[key_column].duplicated(keep=False)
        add(duplicate_mask, key_column, "Duplicate business key", "The business key occurs on more than one record.")

    # Statistical numeric outliers using Tukey's 1.5 x IQR rule.
    for column in dataframe.columns:
        values = pd.to_numeric(dataframe[column], errors="coerce")
        valid = values.dropna()
        if valid.size < 4:
            continue
        q1, q3 = float(valid.quantile(.25)), float(valid.quantile(.75))
        iqr = q3 - q1
        if iqr <= 0:
            continue
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        mask = values.notna() & ((values < lower) | (values > upper))
        add(mask, column, "Potential statistical outlier", f"Value falls outside Tukey IQR bounds [{lower:.3g}, {upper:.3g}]. This is a review signal, not proof of an error.")

    # Simple format signal for the student email field.
    if dataset_name == "students" and "email" in dataframe.columns:
        email = dataframe["email"].fillna("").astype(str).str.strip()
        valid_email = email.str.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
        mask = email.ne("") & ~valid_email
        add(mask, "email", "Email format anomaly", "The value does not match the basic local@domain.tld pattern.")

    # Referential-integrity signals in enrolment data.
    if dataset_name == "enrolments":
        if student_ids is not None and "student_id" in dataframe.columns:
            mask = dataframe["student_id"].notna() & ~dataframe["student_id"].astype(str).isin(set(map(str, student_ids)))
            add(mask, "student_id", "Unmatched student reference", "The referenced student_id is not present in the students dataset.")
        if course_ids is not None and "course_id" in dataframe.columns:
            mask = dataframe["course_id"].notna() & ~dataframe["course_id"].astype(str).isin(set(map(str, course_ids)))
            add(mask, "course_id", "Unmatched course reference", "The referenced course_id is not present in the courses dataset.")

    columns = ["dataset", "record_key", "column", "observed_value", "signal", "explanation"]
    return pd.DataFrame(records, columns=columns)


def analyse_dataset(dataframe: pd.DataFrame, dataset_name: str, all_datasets=None) -> dict:
    """Build a read-only intelligence profile for one loaded dataset."""
    all_datasets = all_datasets or {}
    student_ids = all_datasets.get("students", pd.DataFrame()).get("student_id", pd.Series(dtype=str))
    course_ids = all_datasets.get("courses", pd.DataFrame()).get("course_id", pd.Series(dtype=str))
    numeric = profile_numeric_columns(dataframe)
    categorical = profile_categorical_columns(dataframe)
    anomalies = detect_anomaly_signals(dataframe, dataset_name, student_ids, course_ids)
    total_cells = int(dataframe.shape[0] * dataframe.shape[1])
    missing_cells = int(dataframe.isna().sum().sum())
    blank_cells = int(dataframe.astype(str).apply(lambda col: col.str.strip().eq("")).sum().sum())
    key_column = DATASET_KEYS.get(dataset_name)
    duplicate_keys = int(dataframe[key_column].duplicated(keep=False).sum()) if key_column in dataframe.columns else 0
    return {
        "dataset": dataset_name,
        "records": int(len(dataframe)),
        "columns": int(len(dataframe.columns)),
        "missing_cells": missing_cells,
        "blank_cells": blank_cells,
        "completeness_percent": round(100 * (1 - (missing_cells + blank_cells) / total_cells), 2) if total_cells else 100.0,
        "duplicate_key_rows": duplicate_keys,
        "numeric_profile": numeric,
        "categorical_profile": categorical,
        "anomaly_signals": anomalies,
    }
