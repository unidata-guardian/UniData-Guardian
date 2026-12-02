"""Read-only source-to-staging migration simulation and reconciliation."""
from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd


DATASET_TABLES = {
    "students": ("students.csv", "staging_students", "student_id"),
    "courses": ("courses.csv", "staging_courses", "course_id"),
    "enrolments": ("enrolments.csv", "staging_enrolments", "enrolment_id"),
}


def _normalise(value):
    if pd.isna(value) or str(value).strip() == "":
        return "<NULL>"
    return str(value).strip()


def reconcile_dataset(data_dir, db_path, dataset_name):
    """Compare a source CSV with its staging table without modifying either."""
    if dataset_name not in DATASET_TABLES:
        raise ValueError(f"Unsupported dataset: {dataset_name}")

    csv_name, table_name, key_column = DATASET_TABLES[dataset_name]
    csv_path = Path(data_dir) / csv_name
    if not csv_path.is_file():
        raise FileNotFoundError(f"Source dataset not found: {csv_path}")
    if not Path(db_path).is_file():
        raise FileNotFoundError(f"SQLite database not found: {db_path}")

    source = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    with closing(sqlite3.connect(db_path)) as connection:
        exists = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,),
        ).fetchone()
        if not exists:
            raise ValueError(f"Staging table is missing: {table_name}")
        target = pd.read_sql_query(f'SELECT * FROM "{table_name}"', connection)

    source_columns = list(source.columns)
    target_columns = list(target.columns)
    missing_in_target = [column for column in source_columns if column not in target_columns]
    extra_in_target = [column for column in target_columns if column not in source_columns]

    details = []
    if missing_in_target or extra_in_target:
        for column in missing_in_target:
            details.append({
                "dataset": dataset_name, "record_key": "—", "column": column,
                "source_value": "Present", "staging_value": "Missing",
                "difference_type": "Column missing in staging",
            })
        for column in extra_in_target:
            details.append({
                "dataset": dataset_name, "record_key": "—", "column": column,
                "source_value": "Missing", "staging_value": "Present",
                "difference_type": "Extra staging column",
            })

    common_columns = [column for column in source_columns if column in target_columns]
    source_rows = source.to_dict("records")
    target_rows = target.to_dict("records")

    # Match rows by business key when available; preserve duplicate occurrences.
    def indexed(rows):
        result = {}
        for row in rows:
            key = _normalise(row.get(key_column, "<NO_KEY>"))
            result.setdefault(key, []).append(row)
        return result

    source_index = indexed(source_rows)
    target_index = indexed(target_rows)
    source_keys, target_keys = set(source_index), set(target_index)

    for key in sorted(source_keys - target_keys):
        details.append({
            "dataset": dataset_name, "record_key": key, "column": "—",
            "source_value": "Record present", "staging_value": "Record missing",
            "difference_type": "Missing in staging",
        })
    for key in sorted(target_keys - source_keys):
        details.append({
            "dataset": dataset_name, "record_key": key, "column": "—",
            "source_value": "Record missing", "staging_value": "Record present",
            "difference_type": "Extra in staging",
        })

    for key in sorted(source_keys & target_keys):
        source_group = source_index[key]
        target_group = target_index[key]
        if len(source_group) != len(target_group):
            details.append({
                "dataset": dataset_name, "record_key": key, "column": key_column,
                "source_value": f"{len(source_group)} occurrence(s)",
                "staging_value": f"{len(target_group)} occurrence(s)",
                "difference_type": "Duplicate count mismatch",
            })
        for occurrence, (source_row, target_row) in enumerate(
            zip(source_group, target_group), start=1
        ):
            for column in common_columns:
                source_value = _normalise(source_row.get(column))
                target_value = _normalise(target_row.get(column))
                if source_value != target_value:
                    details.append({
                        "dataset": dataset_name,
                        "record_key": key if len(source_group) == 1 else f"{key} #{occurrence}",
                        "column": column,
                        "source_value": source_value,
                        "staging_value": target_value,
                        "difference_type": "Value mismatch",
                    })

    detail_columns = [
        "dataset", "record_key", "column", "source_value",
        "staging_value", "difference_type",
    ]
    detail_frame = pd.DataFrame(details, columns=detail_columns)
    source_count, target_count = len(source), len(target)
    difference_count = len(detail_frame)
    schema_match = not missing_in_target and not extra_in_target
    status = "RECONCILED" if source_count == target_count and difference_count == 0 and schema_match else "DIFFERENCES FOUND"

    return {
        "dataset": dataset_name,
        "source_table": csv_name,
        "staging_table": table_name,
        "source_records": source_count,
        "staging_records": target_count,
        "record_count_delta": target_count - source_count,
        "source_columns": len(source_columns),
        "staging_columns": len(target_columns),
        "schema_match": schema_match,
        "difference_count": difference_count,
        "status": status,
        "details": detail_frame,
    }


def run_reconciliation(data_dir, db_path):
    """Reconcile all configured datasets and return summaries plus differences."""
    results = [reconcile_dataset(data_dir, db_path, name) for name in DATASET_TABLES]
    summary = pd.DataFrame([
        {key: value for key, value in result.items() if key != "details"}
        for result in results
    ])
    details = pd.concat(
        [result["details"] for result in results],
        ignore_index=True,
    ) if results else pd.DataFrame()
    return summary, details
