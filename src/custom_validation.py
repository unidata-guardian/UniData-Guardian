"""Configurable, safe validation rules for UniData Guardian."""

import re

import pandas as pd


SUPPORTED_RULES = {
    "Not empty": "not_empty",
    "Allowed values": "allowed_values",
    "Numeric range": "numeric_range",
    "Regular expression": "regex",
}


def _is_missing(value):
    """Check scalar missing values without treating ordinary text as missing."""
    try:
        result = pd.isna(value)
        return bool(result) if not hasattr(result, "__len__") else False
    except (TypeError, ValueError):
        return False


def validate_custom_rule(dataframe, dataset_name, column, rule_type, parameters):
    """Return a DataFrame containing rows that fail one configured rule."""
    if column not in dataframe.columns:
        raise ValueError(f"Column '{column}' does not exist in {dataset_name}.")

    parameters = parameters or {}
    findings = []

    for row_number, (index, value) in enumerate(dataframe[column].items(), start=1):
        missing = _is_missing(value)
        text_value = "" if missing else str(value).strip()
        invalid = False
        detail = ""

        if rule_type == "not_empty":
            invalid = missing or text_value == ""
            detail = "Value is missing or empty"

        elif rule_type == "allowed_values":
            allowed = [str(item).strip() for item in parameters.get("allowed_values", [])]
            invalid = missing or text_value not in allowed
            detail = f"Value is not in allowed set: {', '.join(allowed)}"

        elif rule_type == "numeric_range":
            try:
                minimum = float(parameters["minimum"])
                maximum = float(parameters["maximum"])
            except (KeyError, TypeError, ValueError) as error:
                raise ValueError("Provide valid minimum and maximum numeric values.") from error
            if minimum > maximum:
                raise ValueError("Minimum value cannot be greater than maximum.")
            try:
                numeric_value = float(value)
                invalid = missing or not minimum <= numeric_value <= maximum
            except (TypeError, ValueError):
                invalid = True
            detail = f"Value must be between {minimum:g} and {maximum:g}"

        elif rule_type == "regex":
            pattern = str(parameters.get("pattern", ""))
            try:
                compiled_pattern = re.compile(pattern)
            except re.error as error:
                raise ValueError(f"Invalid regular expression: {error}") from error
            invalid = missing or compiled_pattern.fullmatch(text_value) is None
            detail = f"Value does not match pattern: {pattern}"

        else:
            raise ValueError(f"Unsupported rule type: {rule_type}")

        if invalid:
            findings.append(
                {
                    "dataset": dataset_name,
                    "row_number": row_number,
                    "column": column,
                    "value": text_value,
                    "rule": rule_type,
                    "finding": detail,
                }
            )

    return pd.DataFrame(
        findings,
        columns=["dataset", "row_number", "column", "value", "rule", "finding"],
    )
