from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd


# Add workflow input validators here as more file checks are introduced.
EXPECTED_SE_FILENAME = "Supply_Equipments.csv"
REQUIRED_SE_COLUMNS = ("SE_id", "SE_type", "Station_id")


class SEValidationError(ValueError):
    """Raised when the SE input file does not match the expected schema."""


def validate_se_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
    allowed_se_types: Iterable[str],
) -> pd.DataFrame:
    if Path(csv_path).name != EXPECTED_SE_FILENAME:
        raise SEValidationError(
            f"Supply Equipment file must be named {EXPECTED_SE_FILENAME}. "
            f"Received: {Path(csv_path).name}"
        )

    missing_columns = [col for col in REQUIRED_SE_COLUMNS if col not in df.columns]
    if missing_columns:
        raise SEValidationError(
            f"SE file is missing required columns: {', '.join(missing_columns)}"
        )

    if df.empty:
        raise SEValidationError("SE file is empty.")

    validated = df.loc[:, REQUIRED_SE_COLUMNS].copy()

    null_counts = validated.isnull().sum()
    missing_values = [f"{col} ({int(count)})" for col, count in null_counts.items() if count > 0]
    if missing_values:
        raise SEValidationError(
            "SE file has missing values in required columns: "
            + ", ".join(missing_values)
        )

    for col in ("SE_id", "Station_id"):
        validated[col] = pd.to_numeric(validated[col], errors="raise")
        if not (validated[col] % 1 == 0).all():
            raise SEValidationError(f"{col} must contain whole numbers only.")
        validated[col] = validated[col].astype(int)
        if (validated[col] <= 0).any():
            raise SEValidationError(f"{col} must contain positive integers only.")

    validated["SE_type"] = validated["SE_type"].astype(str).str.strip()
    if (validated["SE_type"] == "").any():
        raise SEValidationError("SE_type cannot be blank.")

    duplicated_ids = validated.loc[validated["SE_id"].duplicated(), "SE_id"].unique().tolist()
    if duplicated_ids:
        raise SEValidationError(
            f"SE_id values must be unique. Duplicate values: {duplicated_ids}"
        )

    allowed = {str(value).strip() for value in allowed_se_types if str(value).strip()}
    if not allowed:
        raise SEValidationError("EVSE inputs must provide at least one valid EVSE_type.")

    unknown_types = sorted(set(validated["SE_type"]) - allowed)
    if unknown_types:
        raise SEValidationError(
            "SE_type contains values not found in EVSE inputs: "
            + ", ".join(unknown_types)
        )

    return validated.sort_values("SE_id").reset_index(drop=True)
