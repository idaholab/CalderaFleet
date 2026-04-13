from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd


# Add workflow input validators here as more file checks are introduced.
EXPECTED_STATION_CONFIGURATION_FILENAME = "Station_Configuration.csv"
REQUIRED_STATION_CONFIGURATION_COLUMNS = ("charger_id", "charger_type", "station_id")
EXPECTED_EV_TYPES_FILENAME = "Electric_Vehicle_Types.csv"
REQUIRED_EV_TYPES_COLUMNS = (
    "EV_type",
    "battery_chemistry",
    "usable_battery_size_kWh",
    "range_miles",
    "efficiency_Wh/Mile",
    "AC_charge_rate_kW",
    "DCFC_capable",
    "max_c_rate",
    "pack_voltage_at_peak_power_V",
)


class StationConfigurationValidationError(ValueError):
    """Raised when the station configuration input file does not match the expected schema."""


class EVTypesValidationError(ValueError):
    """Raised when the EV types input file does not match the expected schema."""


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


def validate_station_configuration_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
    allowed_charger_types: Iterable[str],
) -> pd.DataFrame:
    if Path(csv_path).name != EXPECTED_STATION_CONFIGURATION_FILENAME:
        raise StationConfigurationValidationError(
            "Station configuration file must be named "
            f"{EXPECTED_STATION_CONFIGURATION_FILENAME}. "
            f"Received: {Path(csv_path).name}"
        )

    try:
        validated = _validate_required_columns(
            df,
            REQUIRED_STATION_CONFIGURATION_COLUMNS,
            "Station configuration",
        )
    except ValueError as exc:
        raise StationConfigurationValidationError(str(exc)) from exc

    for col in ("charger_id", "station_id"):
        try:
            validated[col] = _to_numeric(validated[col], col)
        except ValueError as exc:
            raise StationConfigurationValidationError(str(exc)) from exc
        if not (validated[col] % 1 == 0).all():
            raise StationConfigurationValidationError(f"{col} must contain whole numbers only.")
        validated[col] = validated[col].astype(int)
        if (validated[col] <= 0).any():
            raise StationConfigurationValidationError(f"{col} must contain positive integers only.")

    validated["charger_type"] = validated["charger_type"].astype(str).str.strip()
    if (validated["charger_type"] == "").any():
        raise StationConfigurationValidationError("charger_type cannot be blank.")

    duplicated_ids = (
        validated.loc[validated["charger_id"].duplicated(), "charger_id"].unique().tolist()
    )
    if duplicated_ids:
        raise StationConfigurationValidationError(
            f"charger_id values must be unique. Duplicate values: {duplicated_ids}"
        )

    allowed = {str(value).strip() for value in allowed_charger_types if str(value).strip()}
    if not allowed:
        raise StationConfigurationValidationError(
            "Charger types must provide at least one valid charger type."
        )

    unknown_types = sorted(set(validated["charger_type"]) - allowed)
    if unknown_types:
        raise StationConfigurationValidationError(
            "charger_type contains values not found in charger types data: "
            + ", ".join(unknown_types)
        )

    return validated.sort_values("charger_id").reset_index(drop=True)


def validate_ev_types_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
) -> pd.DataFrame:
    csv_name = Path(csv_path).name
    if csv_name != EXPECTED_EV_TYPES_FILENAME:
        raise EVTypesValidationError(
            f"Electric vehicle types file must be named {EXPECTED_EV_TYPES_FILENAME}. "
            f"Received: {csv_name}"
        )

    try:
        validated = _validate_required_columns(df, REQUIRED_EV_TYPES_COLUMNS, "EV types")
    except ValueError as exc:
        raise EVTypesValidationError(str(exc)) from exc

    for col in ("EV_type", "battery_chemistry", "DCFC_capable"):
        validated[col] = validated[col].astype(str).str.strip()
        if (validated[col] == "").any():
            raise EVTypesValidationError(f"{col} cannot be blank.")

    duplicated_types = (
        validated.loc[validated["EV_type"].duplicated(), "EV_type"].unique().tolist()
    )
    if duplicated_types:
        raise EVTypesValidationError(
            f"EV_type values must be unique. Duplicate values: {duplicated_types}"
        )

    allowed_chemistries = {"LTO", "LMO", "NMC"}
    unknown_chemistries = sorted(set(validated["battery_chemistry"]) - allowed_chemistries)
    if unknown_chemistries:
        raise EVTypesValidationError(
            "battery_chemistry must be one of LTO, LMO, or NMC. "
            + "Received: "
            + ", ".join(unknown_chemistries)
        )

    numeric_columns = (
        "usable_battery_size_kWh",
        "range_miles",
        "efficiency_Wh/Mile",
        "AC_charge_rate_kW",
        "max_c_rate",
        "pack_voltage_at_peak_power_V",
    )
    for col in numeric_columns:
        try:
            validated[col] = _to_numeric(validated[col], col)
        except ValueError as exc:
            raise EVTypesValidationError(str(exc)) from exc

    non_negative_columns = (
        "usable_battery_size_kWh",
        "range_miles",
        "efficiency_Wh/Mile",
        "AC_charge_rate_kW",
    )
    for col in non_negative_columns:
        if (validated[col] < 0).any():
            raise EVTypesValidationError(f"{col} must contain non-negative values only.")

    dcfc_map = {
        "TRUE": True,
        "FALSE": False,
        "T": True,
        "F": False,
    }
    dcfc_normalized = validated["DCFC_capable"].str.upper()
    invalid_dcfc = sorted(set(dcfc_normalized) - set(dcfc_map))
    if invalid_dcfc:
        raise EVTypesValidationError(
            "DCFC_capable must be one of TRUE, FALSE, T, or F. "
            + "Received: "
            + ", ".join(invalid_dcfc)
        )
    validated["DCFC_capable"] = dcfc_normalized.map(dcfc_map)

    dcfc_rows = validated["DCFC_capable"]
    if (validated.loc[dcfc_rows, "pack_voltage_at_peak_power_V"] < 0).any():
        raise EVTypesValidationError(
            "pack_voltage_at_peak_power_V must be non-negative when DCFC_capable is TRUE."
        )

    if (
        ~(
            (validated.loc[~dcfc_rows, "pack_voltage_at_peak_power_V"] == -1)
            | (validated.loc[~dcfc_rows, "pack_voltage_at_peak_power_V"] >= 0)
        )
    ).any():
        raise EVTypesValidationError(
            "pack_voltage_at_peak_power_V must be -1 or non-negative when DCFC_capable is FALSE."
        )

    return validated.sort_values("EV_type").reset_index(drop=True)
