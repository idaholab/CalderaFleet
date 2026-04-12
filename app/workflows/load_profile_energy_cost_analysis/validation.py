from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd


# Add workflow input validators here as more file checks are introduced.
EXPECTED_SE_FILENAME = "Station_Configuration.csv"
REQUIRED_SE_COLUMNS = ("charger_id", "charger_type", "station_id")


class SEValidationError(ValueError):
    """Raised when the SE input file does not match the expected schema."""


def _validate_required_columns(
    df: pd.DataFrame,
    required_columns: tuple[str, ...],
    label: str,
) -> pd.DataFrame:
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(
            f"{label} file is missing required columns: {', '.join(missing_columns)}"
        )

    if df.empty:
        raise ValueError(f"{label} file is empty.")

    validated = df.loc[:, required_columns].copy()

    null_counts = validated.isnull().sum()
    missing_values = [f"{col} ({int(count)})" for col, count in null_counts.items() if count > 0]
    if missing_values:
        raise ValueError(
            f"{label} file has missing values in required columns: " + ", ".join(missing_values)
        )

    return validated


def _to_numeric(series: pd.Series, column: str) -> pd.Series:
    try:
        return pd.to_numeric(series, errors="raise")
    except Exception as exc:
        raise ValueError(f"{column} must contain numeric values only.") from exc


def validate_se_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
    allowed_se_types: Iterable[str],
) -> pd.DataFrame:
    if Path(csv_path).name != EXPECTED_SE_FILENAME:
        raise SEValidationError(
            f"Station configuration file must be named {EXPECTED_SE_FILENAME}. "
            f"Received: {Path(csv_path).name}"
        )

    try:
        validated = _validate_required_columns(df, REQUIRED_SE_COLUMNS, "SE")
    except ValueError as exc:
        raise SEValidationError(str(exc)) from exc

    for col in ("charger_id", "station_id"):
        try:
            validated[col] = _to_numeric(validated[col], col)
        except ValueError as exc:
            raise SEValidationError(str(exc)) from exc
        if not (validated[col] % 1 == 0).all():
            raise SEValidationError(f"{col} must contain whole numbers only.")
        validated[col] = validated[col].astype(int)
        if (validated[col] <= 0).any():
            raise SEValidationError(f"{col} must contain positive integers only.")

    validated["charger_type"] = validated["charger_type"].astype(str).str.strip()
    if (validated["charger_type"] == "").any():
        raise SEValidationError("charger_type cannot be blank.")

    duplicated_ids = (
        validated.loc[validated["charger_id"].duplicated(), "charger_id"].unique().tolist()
    )
    if duplicated_ids:
        raise SEValidationError(
            f"charger_id values must be unique. Duplicate values: {duplicated_ids}"
        )

    allowed = {str(value).strip() for value in allowed_se_types if str(value).strip()}
    if not allowed:
        raise SEValidationError("EVSE inputs must provide at least one valid EVSE_type.")

    unknown_types = sorted(set(validated["charger_type"]) - allowed)
    if unknown_types:
        raise SEValidationError(
            "charger_type contains values not found in EVSE inputs: "
            + ", ".join(unknown_types)
        )

    return validated.sort_values("charger_id").reset_index(drop=True)
