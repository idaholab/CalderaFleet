from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

##############################################################################
### Add workflow input validators here as more file checks are introduced. ###
##############################################################################

EV_TYPES_BASE_NAME = "Electric_Vehicle_Types"
EXPECTED_EV_TYPES_FILENAME = EV_TYPES_BASE_NAME+".csv"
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
OPTIONAL_EV_TYPES_COLUMNS = (
)

# TODO TODO TODO
## TODO: Merge this with the other 'Electric_Vehicle_Types' file definition so they're the same
ALT_EV_TYPES_BASE_NAME = "Electric_Vehicle_Types"
EXPECTED_ALT_EV_TYPES_FILENAME = ALT_EV_TYPES_BASE_NAME+".csv"
REQUIRED_ALT_EV_TYPES_COLUMNS = (
    "vehicle_type",
    "battery_size_kWh",
    "efficiency_miles_per_kWh"
)
OPTIONAL_ALT_EV_TYPES_COLUMNS = (
    ## battery_chemistry
    ## max_c_rate
)

CHARGER_TYPES_BASE_NAME = "Charger_Types"
EXPECTED_CHARGER_TYPES_FILENAME = CHARGER_TYPES_BASE_NAME+".csv"
REQUIRED_CHARGER_TYPES_COLUMNS = (
    "EVSE_type",
    "EVSE_level",
    "EVSE_phase_connection",
    "AC/DC_power_limit_kW",
    "AC/DC_voltage_limits_V",
    "AC/DC_current_limit_A",
    "standby_real_power_kW",
    "standby_reactive_power_kVAR",
)
OPTIONAL_CHARGER_TYPES_COLUMNS = (
)

FLEET_VEHICLES_BASE_NAME = "Fleet_Vehicles"
EXPECTED_FLEET_VEHICLES_FILENAME = FLEET_VEHICLES_BASE_NAME+".csv"
REQUIRED_FLEET_VEHICLES_COLUMNS = (
    "vehicle_id",
    "vehicle_type",
    "start_SOC_percent",
    "target_end_SOC_percent"
)
OPTIONAL_FLEET_VEHICLES_COLUMNS = (
)

LOCATIONS_BASE_NAME = "Locations"
EXPECTED_LOCATIONS_FILENAME = LOCATIONS_BASE_NAME+".csv"
REQUIRED_LOCATIONS_COLUMNS = (
    "location_id",
    "latitude",
    "longitude",
    "short_description",
    "long_description"
)
OPTIONAL__LOCATIONS_COLUMNS = (
)

TRIPS_BASE_NAME = "Trips"
EXPECTED_TRIPS_FILENAME = TRIPS_BASE_NAME+".csv"
REQUIRED_TRIPS_COLUMNS = (
    "vehicle_id",
    "departure_location_id",
    "departure_time",
    "arrival_location_id",
    "arrival_time"
)
OPTIONAL__TRIPS_COLUMNS = (
)

DWELL_CHARGING_BASE_NAME = "Dwell_Charging"
EXPECTED_DWELL_CHARGING_FILENAME = DWELL_CHARGING_BASE_NAME+".csv"
REQUIRED_DWELL_CHARGING_COLUMNS = (
    "location_id",
    "EVSE_type",
    "number_of_ports"
)
OPTIONAL__DWELL_CHARGING_COLUMNS = (
)

MIDROUTE_CHARGING_BASE_NAME = "Midroute_Charging"
EXPECTED_MIDROUTE_CHARGING_FILENAME = MIDROUTE_CHARGING_BASE_NAME+".csv"
REQUIRED_MIDROUTE_CHARGING_COLUMNS = (
    "location_id",
    "EVSE_type",
    "number_of_ports"
)
OPTIONAL__MIDROUTE_CHARGING_COLUMNS = (
)

STATION_CONFIGURATION_BASE_NAME = "Station_Configuration"
EXPECTED_STATION_CONFIGURATION_FILENAME = STATION_CONFIGURATION_BASE_NAME+".csv"
REQUIRED_STATION_CONFIGURATION_COLUMNS = (
    "charger_id",
    "charger_type",
    "station_id"
)
OPTIONAL__STATION_CONFIGURATION_COLUMNS = (
)

DWELL_EVENTS_BASE_NAME = "Dwell_Events"
EXPECTED_DWELL_EVENTS_FILENAME = DWELL_EVENTS_BASE_NAME+".csv"
REQUIRED_DWELL_EVENTS_COLUMNS = (
    "dwell_event_id",
    "charger_id",
    "electric_vehicle_id",
    "electric_vehicle_type",
    "dwell_start_time_hrs",
    "dwell_end_time_hrs",
    "arrival_soc_ratio",
    "departure_soc_ratio",
)
OPTIONAL_DWELL_EVENTS_COLUMNS = (
)

###
###
###

REQUIRED_CDM_WORKBOOK_SHEETS = (
    ALT_EV_TYPES_BASE_NAME,
    FLEET_VEHICLES_BASE_NAME,
    LOCATIONS_BASE_NAME,
    TRIPS_BASE_NAME,
    DWELL_CHARGING_BASE_NAME
)

OPTIONAL_CDM_WORKBOOK_SHEETS = (
    CHARGER_TYPES_BASE_NAME,
    MIDROUTE_CHARGING_BASE_NAME
)

EXPECTED_ICM_WORKBOOK_SHEETS = (
    EV_TYPES_BASE_NAME,
    CHARGER_TYPES_BASE_NAME,
    STATION_CONFIGURATION_BASE_NAME,
    DWELL_EVENTS_BASE_NAME,
)


class StationConfigurationValidationError(ValueError):
    """Raised when the station configuration input file does not match the expected schema."""


class EVTypesValidationError(ValueError):
    """Raised when the EV types input file does not match the expected schema."""


class ChargerTypesValidationError(ValueError):
    """Raised when the charger types input file does not match the expected schema."""


class DwellEventsValidationError(ValueError):
    """Raised when the dwell events input file does not match the expected schema."""


class ICMWorkbookValidationError(ValueError):
    """Raised when the uploaded ICM workbook does not match the expected sheet layout."""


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


def validate_icm_workbook_sheet_names(sheet_names: Iterable[str]) -> tuple[str, ...]:
    normalized_sheet_names = tuple(str(name).strip() for name in sheet_names)
    if normalized_sheet_names != EXPECTED_ICM_WORKBOOK_SHEETS:
        expected = ", ".join(EXPECTED_ICM_WORKBOOK_SHEETS)
        received = ", ".join(normalized_sheet_names) if normalized_sheet_names else "none"
        raise ICMWorkbookValidationError(
            "Uploaded workbook sheets must appear in this order: "
            f"{expected}. Received: {received}"
        )
    return normalized_sheet_names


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


def validate_charger_types_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
) -> pd.DataFrame:
    csv_name = Path(csv_path).name
    if csv_name != EXPECTED_CHARGER_TYPES_FILENAME:
        raise ChargerTypesValidationError(
            f"Charger types file must be named {EXPECTED_CHARGER_TYPES_FILENAME}. "
            f"Received: {csv_name}"
        )

    try:
        validated = _validate_required_columns(
            df,
            REQUIRED_CHARGER_TYPES_COLUMNS,
            "Charger types",
        )
    except ValueError as exc:
        raise ChargerTypesValidationError(str(exc)) from exc

    for col in ("EVSE_type", "EVSE_level", "EVSE_phase_connection"):
        validated[col] = validated[col].astype(str).str.strip()
        if (validated[col] == "").any():
            raise ChargerTypesValidationError(f"{col} cannot be blank.")

    duplicated_types = (
        validated.loc[validated["EVSE_type"].duplicated(), "EVSE_type"].unique().tolist()
    )
    if duplicated_types:
        raise ChargerTypesValidationError(
            f"EVSE_type values must be unique. Duplicate values: {duplicated_types}"
        )

    allowed_levels = {"L1", "L2", "DCFC"}
    unknown_levels = sorted(set(validated["EVSE_level"]) - allowed_levels)
    if unknown_levels:
        raise ChargerTypesValidationError(
            "EVSE_level must be one of L1, L2, or DCFC. "
            + "Received: "
            + ", ".join(unknown_levels)
        )

    phase_normalized = validated["EVSE_phase_connection"].str.lower()
    allowed_phase_connections = {"1", "3", "one", "three"}
    unknown_phase_connections = sorted(set(phase_normalized) - allowed_phase_connections)
    if unknown_phase_connections:
        raise ChargerTypesValidationError(
            "EVSE_phase_connection must be one of 1, 3, one, or three. "
            + "Received: "
            + ", ".join(unknown_phase_connections)
        )

    numeric_columns = (
        "AC/DC_power_limit_kW",
        "AC/DC_voltage_limits_V",
        "AC/DC_current_limit_A",
        "standby_real_power_kW",
        "standby_reactive_power_kVAR",
    )
    for col in numeric_columns:
        try:
            validated[col] = _to_numeric(validated[col], col)
        except ValueError as exc:
            raise ChargerTypesValidationError(str(exc)) from exc

    if (validated["AC/DC_power_limit_kW"] <= 0).any():
        raise ChargerTypesValidationError("AC/DC_power_limit_kW must contain values greater than 0.")

    dcfc_rows = validated["EVSE_level"] == "DCFC"
    if (validated.loc[dcfc_rows, "AC/DC_voltage_limits_V"] <= 0).any():
        raise ChargerTypesValidationError(
            "AC/DC_voltage_limits_V must be greater than 0 when EVSE_level is DCFC."
        )

    if (
        ~(
            (validated.loc[~dcfc_rows, "AC/DC_voltage_limits_V"] > 0)
            | (validated.loc[~dcfc_rows, "AC/DC_voltage_limits_V"] == -1)
        )
    ).any():
        raise ChargerTypesValidationError(
            "AC/DC_voltage_limits_V must be greater than 0 or -1 when EVSE_level is L1 or L2."
        )

    if (validated.loc[dcfc_rows, "AC/DC_current_limit_A"] <= 0).any():
        raise ChargerTypesValidationError(
            "AC/DC_current_limit_A must be greater than 0 when EVSE_level is DCFC."
        )

    if (
        ~(
            (validated.loc[~dcfc_rows, "AC/DC_current_limit_A"] > 0)
            | (validated.loc[~dcfc_rows, "AC/DC_current_limit_A"] == -1)
        )
    ).any():
        raise ChargerTypesValidationError(
            "AC/DC_current_limit_A must be greater than 0 or -1 when EVSE_level is L1 or L2."
        )

    if (validated["standby_real_power_kW"] < 0).any():
        raise ChargerTypesValidationError(
            "standby_real_power_kW must contain non-negative values only."
        )

    return validated.sort_values("EVSE_type").reset_index(drop=True)


def validate_dwell_events_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
    allowed_charger_ids: Iterable[int],
    allowed_ev_types: Iterable[str],
) -> pd.DataFrame:
    csv_name = Path(csv_path).name
    if csv_name != EXPECTED_DWELL_EVENTS_FILENAME:
        raise DwellEventsValidationError(
            f"Dwell events file must be named {EXPECTED_DWELL_EVENTS_FILENAME}. "
            f"Received: {csv_name}"
        )

    try:
        validated = _validate_required_columns(
            df,
            REQUIRED_DWELL_EVENTS_COLUMNS,
            "Dwell events",
        )
    except ValueError as exc:
        raise DwellEventsValidationError(str(exc)) from exc

    for col in ("dwell_event_id", "charger_id", "electric_vehicle_id"):
        try:
            validated[col] = _to_numeric(validated[col], col)
        except ValueError as exc:
            raise DwellEventsValidationError(str(exc)) from exc
        if not (validated[col] % 1 == 0).all():
            raise DwellEventsValidationError(f"{col} must contain whole numbers only.")
        validated[col] = validated[col].astype(int)
        if (validated[col] <= 0).any():
            raise DwellEventsValidationError(f"{col} must contain positive integers only.")

    validated["electric_vehicle_type"] = (
        validated["electric_vehicle_type"].astype(str).str.strip()
    )
    if (validated["electric_vehicle_type"] == "").any():
        raise DwellEventsValidationError("electric_vehicle_type cannot be blank.")

    duplicated_ids = (
        validated.loc[validated["dwell_event_id"].duplicated(), "dwell_event_id"]
        .unique()
        .tolist()
    )
    if duplicated_ids:
        raise DwellEventsValidationError(
            f"dwell_event_id values must be unique. Duplicate values: {duplicated_ids}"
        )

    for col in (
        "dwell_start_time_hrs",
        "dwell_end_time_hrs",
        "arrival_soc_ratio",
        "departure_soc_ratio",
    ):
        try:
            validated[col] = _to_numeric(validated[col], col)
        except ValueError as exc:
            raise DwellEventsValidationError(str(exc)) from exc

    if (validated["dwell_start_time_hrs"] < 0).any():
        raise DwellEventsValidationError(
            "dwell_start_time_hrs must contain non-negative values only."
        )

    if (validated["dwell_end_time_hrs"] <= validated["dwell_start_time_hrs"]).any():
        raise DwellEventsValidationError(
            "dwell_end_time_hrs must be greater than dwell_start_time_hrs."
        )

    for col in ("arrival_soc_ratio", "departure_soc_ratio"):
        if ((validated[col] < 0) | (validated[col] > 1)).any():
            raise DwellEventsValidationError(f"{col} must contain values between 0 and 1.")

    if (validated["departure_soc_ratio"] < validated["arrival_soc_ratio"]).any():
        raise DwellEventsValidationError(
            "departure_soc_ratio must be greater than or equal to arrival_soc_ratio."
        )

    allowed_charger_ids_set = {int(value) for value in allowed_charger_ids}
    unknown_charger_ids = sorted(set(validated["charger_id"]) - allowed_charger_ids_set)
    if unknown_charger_ids:
        raise DwellEventsValidationError(
            "charger_id contains values not found in station configuration data: "
            + ", ".join(str(value) for value in unknown_charger_ids)
        )

    allowed_ev_types_set = {
        str(value).strip() for value in allowed_ev_types if str(value).strip()
    }
    unknown_ev_types = sorted(set(validated["electric_vehicle_type"]) - allowed_ev_types_set)
    if unknown_ev_types:
        raise DwellEventsValidationError(
            "electric_vehicle_type contains values not found in electric vehicle types data: "
            + ", ".join(unknown_ev_types)
        )

    return validated.sort_values("dwell_event_id").reset_index(drop=True)
