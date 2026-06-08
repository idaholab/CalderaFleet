from __future__ import annotations

from pathlib import Path
from typing import Iterable
from app.ui_helpers import (
    arcDistanceOnEarthSphere
)

import pandas as pd




########################################
###  Helper Functions for Validation ###
########################################

def _to_numeric(series: pd.Series, column: str) -> pd.Series:
    try:
        return pd.to_numeric(series, errors="raise")
    except Exception as exc:
        raise ValueError(f"{column} must contain numeric values only.") from exc

def _validate_dataframe_columns_helper(
    df: pd.DataFrame,
    required_columns: list[str, ...],
    optional_columns: list[str, ...],
    numeric_columns: list[str, ...],
    nonnegative_columns: list[str, ...],
    ok_to_be_empty: boolean,
    label: str,
) -> pd.DataFrame:
    
    # First check if the dataframe is empty.
    if df.empty:
        if( not ok_to_be_empty ):
            raise ValueError(f"{label} file is empty.")

    # First, check that we're not missing any required columns.
    missing_required_columns = [col for col in required_columns if col not in df.columns]
    if missing_required_columns:
        raise ValueError(
            f"{label} file is missing required columns: {', '.join(missing_required_columns)}"
        )
    
    # If we're empty and it's okay to be empty
    # then we return after checking the column names.
    if df.empty and ok_to_be_empty:
        return df.copy()

    # Make sure there aren't any empty values in the required columns.
    validated_required = df.loc[:, required_columns].copy()
    null_counts = validated_required.isnull().sum()
    missing_values = [f"{col} ({int(count)})" for col, count in null_counts.items() if count > 0]
    if missing_values:
        raise ValueError(
            f"{label} file has missing values in required columns: " + ", ".join(missing_values)
        )
    
    # For each optional column that is present, check that it doesn't have empty values.
    optional_columns_present = [col for col in optional_columns if col in df.columns]
    if optional_columns_present:
        optional_col_df = df.loc[:,optional_columns_present].copy()
        null_counts = optional_col_df.isnull().sum()
        missing_values = [f"{col} ({int(count)})" for col, count in null_counts.items() if count > 0]
        if missing_values:
            raise ValueError(
                f"{label} file has missing values in an optional column: " + ", ".join(missing_values)
            )
    
    validated_all = df.loc[:, (list(required_columns) + list(optional_columns_present)) ].copy()
    
    # Check that numeric columns are numeric.
    for col in numeric_columns:
        if( col in df.columns ):
            validated_all[col] = _to_numeric(validated_all[col], col)

    # Check that nonnegative columns are nonnegative.
    for col in nonnegative_columns:
        if( col in df.columns ):
            if (validated_all[col] < 0).any():
                raise ValueError(f"{col} must contain non-negative values only.")

    return validated_all


def validate_workbook_sheet_names_general(sheet_names: Iterable[str], REQUIRED_SHEETS, OPTIONAL_SHEETS) -> list[str, ...]:
    normalized_sheet_names = [ str(name).strip() for name in sheet_names ]
    normalized_required_sheet_names = []
    normalized_optional_sheet_names = []
    for s in normalized_sheet_names:
        if( s in REQUIRED_SHEETS ):
            normalized_required_sheet_names.append(s)
        if( s in OPTIONAL_SHEETS ):
            normalized_optional_sheet_names.append(s)
    normalized_required_sheet_names.sort()
    normalized_optional_sheet_names.sort()
    ORDERED_REQUIRED_SHEETS = REQUIRED_SHEETS.copy()
    ORDERED_REQUIRED_SHEETS.sort()
    ORDERED_OPTIONAL_SHEETS = OPTIONAL_SHEETS.copy()
    ORDERED_OPTIONAL_SHEETS.sort()
    if normalized_required_sheet_names != ORDERED_REQUIRED_SHEETS:
        expected_required = ", ".join(REQUIRED_SHEETS)
        expected_optional = ", ".join(OPTIONAL_SHEETS)
        received_required = ", ".join(normalized_required_sheet_names) if normalized_required_sheet_names else "none"
        received_optional = ", ".join(normalized_optional_sheet_names) if normalized_optional_sheet_names else "none"
        raise ICMCDMWorkbookValidationError(
            "Error: Missing sheets. Uploaded excel file must contain the following sheets: "+\
            f"{expected_required}, with optional sheets: {expected_optional}. However, "+\
            f"only these required sheets were received: {received_required}, and these optional sheets were recieved: {received_optional}."
        )
    return normalized_sheet_names

def validate_icm_workbook_sheet_names(sheet_names: Iterable[str]) -> list[str, ...]:
    return validate_workbook_sheet_names_general( sheet_names, REQUIRED_ICM_WORKBOOK_SHEETS, OPTIONAL_ICM_WORKBOOK_SHEETS )

def validate_cdm_workbook_sheet_names(sheet_names: Iterable[str]) -> list[str, ...]:
    return validate_workbook_sheet_names_general( sheet_names, REQUIRED_CDM_WORKBOOK_SHEETS, OPTIONAL_CDM_WORKBOOK_SHEETS )
    






##############################################################
### Error classes that specify which file had the problem. ###
##############################################################

class EVTypesValidationError(ValueError):
    """Raised when the EV types input file does not match the expected schema."""

class EVTypesV2ValidationError(ValueError):
    """Raised when the EV types input file does not match the expected schema."""

class ChargerTypesValidationError(ValueError):
    """Raised when the charger types input file does not match the expected schema."""

class FleetVehiclesValidationError(ValueError):
    """Raised when the charger types input file does not match the expected schema."""

class LocationsValidationError(ValueError):
    """Raised when the charger types input file does not match the expected schema."""

class StationLocationsValidationError(ValueError):
    """Raised when the charger types input file does not match the expected schema."""

class TripsValidationError(ValueError):
    """Raised when the charger types input file does not match the expected schema."""

class DwellChargingValidationError(ValueError):
    """Raised when the charger types input file does not match the expected schema."""

class MidrouteChargingValidationError(ValueError):
    """Raised when the charger types input file does not match the expected schema."""

class StationConfigurationValidationError(ValueError):
    """Raised when the station configuration input file does not match the expected schema."""

class DwellEventsValidationError(ValueError):
    """Raised when the dwell events input file does not match the expected schema."""

class ICMCDMWorkbookValidationError(ValueError):
    """Raised when the uploaded ICM workbook does not match the expected sheet layout."""




##############################################################################
### Add workflow input validators here as more file checks are introduced. ###
##############################################################################

ICM_EV_INPUTS_BASE_NAME = "EV_inputs"
EXPECTED_ICM_EV_INPUTS_FILENAME = ICM_EV_INPUTS_BASE_NAME+".csv"
REQUIRED_ICM_EV_INPUTS_COLUMNS = [
    "EV_type",
    "battery_chemistry",
    "usable_battery_size_kWh",
    "range_miles",
    "efficiency_Wh/Mile",
    "AC_charge_rate_kW",
    "DCFC_capable",
    "max_c_rate",
    "pack_voltage_at_peak_power_V"
]
OPTIONAL_ICM_EV_INPUTS_COLUMNS = [
]
NUMERIC_ICM_EV_INPUTS_COLUMNS = [
    "usable_battery_size_kWh",
    "range_miles",
    "efficiency_Wh/Mile",
    "AC_charge_rate_kW",
    "max_c_rate",
    "pack_voltage_at_peak_power_V"
]
NONNEGATIVE_ICM_EV_INPUTS_COLUMNS = [
    "usable_battery_size_kWh",
    "range_miles",
    "efficiency_Wh/Mile",
    "AC_charge_rate_kW"
]

###
###
###

ELECTRIC_VEHICLE_TYPES_BASE_NAME = "Electric_Vehicle_Types"
EXPECTED_ELECTRIC_VEHICLE_TYPES_FILENAME = ELECTRIC_VEHICLE_TYPES_BASE_NAME+".csv"
REQUIRED_ELECTRIC_VEHICLE_TYPES_COLUMNS = [
    "vehicle_type",
    "battery_size_kWh",
    "efficiency_miles_per_kWh"
]
OPTIONAL_ELECTRIC_VEHICLE_TYPES_COLUMNS = [
    "battery_chemistry",
    "range_miles",       ### <--------- I don't want to include this. We don't need it.
    "AC_charge_rate_kW", ### <--------- I don't want to include this. We don't think we need it.
    "DCFC_capable",      ### <--------- I don't want to include this. We don't need it. All EVs of the future will be DCFC capable.
    "max_c_rate",
    "pack_voltage_at_peak_power_V"  ### <--------- I don't want to include this. We don't think we need it.
]
NUMERIC_ELECTRIC_VEHICLE_TYPES_COLUMNS = [
    "battery_size_kWh",
    "efficiency_miles_per_kWh",
    "range_miles",
    "AC_charge_rate_kW",
    "max_c_rate",
    "pack_voltage_at_peak_power_V"
]
NONNEGATIVE_ELECTRIC_VEHICLE_TYPES_COLUMNS = [
    "usable_battery_size_kWh",
    "range_miles",
    "efficiency_Wh/Mile",
    "AC_charge_rate_kW"
    ### "max_c_rate"  ### <--- This should be here, but since '-1' is the default value for PHEVs then I have to leave it off for now.
]

###
###
###

CHARGER_TYPES_BASE_NAME = "Charger_Types"
EXPECTED_CHARGER_TYPES_FILENAME = CHARGER_TYPES_BASE_NAME+".csv"
REQUIRED_CHARGER_TYPES_COLUMNS = [
    "charger_type",
    "charger_level",
    "charger_phase_connection",
    "AC/DC_power_limit_kW",
    "AC/DC_voltage_limits_V",
    "AC/DC_current_limit_A",
    "standby_real_power_kW",
    "standby_reactive_power_kVAR"
]
OPTIONAL_CHARGER_TYPES_COLUMNS = [
]
NUMERIC_CHARGER_TYPES_COLUMNS = [
    "AC/DC_power_limit_kW",
    "AC/DC_voltage_limits_V",
    "AC/DC_current_limit_A",
    "standby_real_power_kW",
    "standby_reactive_power_kVAR"
]
NONNEGATIVE_CHARGER_TYPES_COLUMNS = [
]

###
###
###

FLEET_VEHICLES_BASE_NAME = "Fleet_Vehicles"
EXPECTED_FLEET_VEHICLES_FILENAME = FLEET_VEHICLES_BASE_NAME+".csv"
REQUIRED_FLEET_VEHICLES_COLUMNS = [
    "vehicle_id",
    "vehicle_type",
    "start_SOC_percent"
]
OPTIONAL_FLEET_VEHICLES_COLUMNS = [
    "target_end_SOC_percent"
]
NUMERIC_FLEET_VEHICLES_COLUMNS = [
    "vehicle_id",
    "start_SOC_percent",
    "target_end_SOC_percent"
]
NONNEGATIVE_FLEET_VEHICLES_COLUMNS = [
    "vehicle_id",
    "start_SOC_percent",
    "target_end_SOC_percent"
]

###
###
###

LOCATIONS_BASE_NAME = "Locations"
EXPECTED_LOCATIONS_FILENAME = LOCATIONS_BASE_NAME+".csv"
REQUIRED_LOCATIONS_COLUMNS = [
    "location_id",
    "latitude",
    "longitude",
    "short_description",
    "long_description"
]
OPTIONAL_LOCATIONS_COLUMNS = [
]
NUMERIC_LOCATIONS_COLUMNS = [
    "location_id",
    "latitude",
    "longitude"
]
NONNEGATIVE_LOCATIONS_COLUMNS = [
]

###
###
###

STATION_LOCATIONS_BASE_NAME = "Station_Locations"
EXPECTED_STATION_LOCATIONS_FILENAME = STATION_LOCATIONS_BASE_NAME+".csv"
REQUIRED_STATION_LOCATIONS_COLUMNS = [
    "station_id",
    "location_id"
]
OPTIONAL_STATION_LOCATIONS_COLUMNS = [
    "station_type"
]
NUMERIC_STATION_LOCATIONS_COLUMNS = [
    "station_id",
    "location_id"
]
NONNEGATIVE_STATION_LOCATIONS_COLUMNS = [
]

###
###
###

TRIPS_BASE_NAME = "Trips"
EXPECTED_TRIPS_FILENAME = TRIPS_BASE_NAME+".csv"
REQUIRED_TRIPS_COLUMNS = [
    "vehicle_id",
    "departure_location_id",
    "departure_time",
    "arrival_location_id",
    "arrival_time"
]
OPTIONAL_TRIPS_COLUMNS = [
]
NUMERIC_TRIPS_COLUMNS = [
    "vehicle_id",
    "departure_location_id",
    "arrival_location_id"
]
NONNEGATIVE_TRIPS_COLUMNS = [
    "vehicle_id",
    "departure_location_id",
    "arrival_location_id"
]

###
###
###

DWELL_CHARGING_BASE_NAME = "Dwell_Charging"
EXPECTED_DWELL_CHARGING_FILENAME = DWELL_CHARGING_BASE_NAME+".csv"
REQUIRED_DWELL_CHARGING_COLUMNS = [
    "location_id",
    "charger_type",
    "number_of_ports"
]
OPTIONAL_DWELL_CHARGING_COLUMNS = [
]
NUMERIC_DWELL_CHARGING_COLUMNS = [
    "location_id",
    "number_of_ports"
]
NONNEGATIVE_DWELL_CHARGING_COLUMNS = [
    "location_id",
    "number_of_ports"
]

###
###
###

MIDROUTE_CHARGING_BASE_NAME = "Midroute_Charging"
EXPECTED_MIDROUTE_CHARGING_FILENAME = MIDROUTE_CHARGING_BASE_NAME+".csv"
REQUIRED_MIDROUTE_CHARGING_COLUMNS = [
    "location_id",
    "charger_type",
    "number_of_ports"
]
OPTIONAL_MIDROUTE_CHARGING_COLUMNS = [
]
NUMERIC_MIDROUTE_CHARGING_COLUMNS = [
    "location_id",
    "number_of_ports"
]
NONNEGATIVE_MIDROUTE_CHARGING_COLUMNS = [
    "location_id",
    "number_of_ports"
]

###
###
###

STATION_CONFIGURATION_BASE_NAME = "Station_Configuration"
EXPECTED_STATION_CONFIGURATION_FILENAME = STATION_CONFIGURATION_BASE_NAME+".csv"
REQUIRED_STATION_CONFIGURATION_COLUMNS = [
    "charger_id",
    "charger_type",
    "station_id"
]
OPTIONAL_STATION_CONFIGURATION_COLUMNS = [
]
NUMERIC_STATION_CONFIGURATION_COLUMNS = [
    "charger_id",
    "station_id"
]
NONNEGATIVE_STATION_CONFIGURATION_COLUMNS = [
    "charger_id",
    "station_id"
]

###
###
###

DWELL_EVENTS_BASE_NAME = "Dwell_Events"
EXPECTED_DWELL_EVENTS_FILENAME = DWELL_EVENTS_BASE_NAME+".csv"
REQUIRED_DWELL_EVENTS_COLUMNS = [
    "dwell_event_id",
    "charger_id",
    "vehicle_id",
    "vehicle_type",
    "dwell_start_time_hrs",
    "dwell_end_time_hrs",
    "arrival_SOC_percent",
    "departure_SOC_percent"
]
OPTIONAL_DWELL_EVENTS_COLUMNS = [
]
NUMERIC_DWELL_EVENTS_COLUMNS = [
    "dwell_event_id",
    "charger_id",
    "vehicle_id",
    "dwell_start_time_hrs",
    "dwell_end_time_hrs",
    "arrival_SOC_percent",
    "departure_SOC_percent"
]
NONNEGATIVE_DWELL_EVENTS_COLUMNS = [
    "dwell_start_time_hrs"
]

##################
##################
##################
##################
##################

REQUIRED_CDM_WORKBOOK_SHEETS = [
    ELECTRIC_VEHICLE_TYPES_BASE_NAME,
    FLEET_VEHICLES_BASE_NAME,
    LOCATIONS_BASE_NAME,
    TRIPS_BASE_NAME
]

OPTIONAL_CDM_WORKBOOK_SHEETS = [
    CHARGER_TYPES_BASE_NAME,
    DWELL_CHARGING_BASE_NAME,
    MIDROUTE_CHARGING_BASE_NAME
]

###
###

REQUIRED_ICM_WORKBOOK_SHEETS = [
    ELECTRIC_VEHICLE_TYPES_BASE_NAME,
    STATION_CONFIGURATION_BASE_NAME,
    DWELL_EVENTS_BASE_NAME
]

OPTIONAL_ICM_WORKBOOK_SHEETS = [
    CHARGER_TYPES_BASE_NAME,
    LOCATIONS_BASE_NAME,
    STATION_LOCATIONS_BASE_NAME
]

###
###
###














#########################
##########################
###########################
############################
## ICM_EV_TYPES validation ##
############################
###########################
##########################
#########################

def validate_icm_ev_inputs_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
) -> pd.DataFrame:
    csv_name = Path(csv_path).name
    if csv_name != EXPECTED_ICM_EV_INPUTS_FILENAME:
        raise EVTypesValidationError(
            f"{ICM_EV_INPUTS_BASE_NAME} file must be named {EXPECTED_ICM_EV_INPUTS_FILENAME}. "
            f"Received: {csv_name}"
        )

    try:
        validated = _validate_dataframe_columns_helper(
            df,
            REQUIRED_ICM_EV_INPUTS_COLUMNS,
            OPTIONAL_ICM_EV_INPUTS_COLUMNS,
            NUMERIC_ICM_EV_INPUTS_COLUMNS,
            NONNEGATIVE_ICM_EV_INPUTS_COLUMNS,
            False, # <-- boolean value 'ok_to_be_empty' 
            "ICM EV inputs"
        )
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







################################
##################################
####################################
######################################
## ELECTRIC_VEHICLE_TYPES validation ##
######################################
####################################
##################################
################################

def validate_electric_vehicle_types_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
) -> pd.DataFrame:
    csv_name = Path(csv_path).name
    if csv_name != EXPECTED_ELECTRIC_VEHICLE_TYPES_FILENAME:
        raise EVTypesV2ValidationError(
            f"{ELECTRIC_VEHICLE_TYPES_BASE_NAME} file must be named {EXPECTED_ELECTRIC_VEHICLE_TYPES_FILENAME}. "
            f"Received: {csv_name}"
        )

    try:
        validated = _validate_dataframe_columns_helper(
            df,
            REQUIRED_ELECTRIC_VEHICLE_TYPES_COLUMNS,
            OPTIONAL_ELECTRIC_VEHICLE_TYPES_COLUMNS,
            NUMERIC_ELECTRIC_VEHICLE_TYPES_COLUMNS,
            NONNEGATIVE_ELECTRIC_VEHICLE_TYPES_COLUMNS,
            False, # <-- boolean value 'ok_to_be_empty' 
            "Electric vehicle types"
        )
    except ValueError as exc:
        raise EVTypesV2ValidationError(str(exc)) from exc

    # Check for uniqueness (no duplicates) and non-empty-string of 'vehicle_type'
    for col in ["vehicle_type"]:
        validated[col] = validated[col].astype(str).str.strip()
        if (validated[col] == "").any():
            raise EVTypesV2ValidationError(f"{col} cannot be blank.")
    duplicated_types = (
        validated.loc[validated["vehicle_type"].duplicated(), "vehicle_type"].unique().tolist()
    )
    if duplicated_types:
        raise EVTypesV2ValidationError(
            f"EV_type values must be unique. Duplicate values: {duplicated_types}"
        )
    
    # Check battery chemistries if the optional column is present.
    if( "battery_chemistry" in validated.columns ):
        allowed_chemistries = {"LTO", "LMO", "NMC"}
        unknown_chemistries = sorted(set(validated["battery_chemistry"]) - allowed_chemistries)
        if unknown_chemistries:
            raise EVTypesV2ValidationError(
                "battery_chemistry must be one of LTO, LMO, or NMC. "
                + "Received: "
                + ", ".join(unknown_chemistries)
            )
    
    # Check the range_miles column if that column is present.
    if( "range_miles" in validated.columns ):
        battery_size_kWh = validated["battery_size_kWh"].tolist()
        efficiency_miles_per_kWh = validated["efficiency_miles_per_kWh"].tolist()
        range_miles = validated["range_miles"].tolist()
        for jjj in range(0,len(validated)):
            if( abs( range_miles[jjj] - (battery_size_kWh[jjj]*efficiency_miles_per_kWh[jjj]) ) > 1e-5 ):
                raise EVTypesV2ValidationError(
                    "If 'range_miles' column is included then it must be consistent with columns 'battery_size_kWh' and 'efficiency_miles_per_kWh'."
                    + "Received: "
                    + ", ".join([
                        "range_miles:"+str(range_miles[jjj]),
                        "battery_size_kWh:"+str(battery_size_kWh[jjj]),
                        "efficiency_miles_per_kWh:"+str(efficiency_miles_per_kWh[jjj])
                    ])
                )

    # Check DCFC_capable and pack_voltage_at_peak_power_V
    if( "DCFC_capable" in validated.columns ):
        dcfc_map = {
            "TRUE": True,
            "FALSE": False,
            "T": True,
            "F": False,
        }
        dcfc_normalized = validated["DCFC_capable"].str.upper()
        invalid_dcfc = sorted(set(dcfc_normalized) - set(dcfc_map))
        if invalid_dcfc:
            raise EVTypesV2ValidationError(
                "DCFC_capable must be one of TRUE, FALSE, T, or F. "
                + "Received: "
                + ", ".join(invalid_dcfc)
            )
        validated["DCFC_capable"] = dcfc_normalized.map(dcfc_map)

        if( "pack_voltage_at_peak_power_V" in validated.columns ):
            dcfc_rows = validated["DCFC_capable"]
            if (validated.loc[dcfc_rows, "pack_voltage_at_peak_power_V"] < 0).any():
                raise EVTypesV2ValidationError(
                    "pack_voltage_at_peak_power_V must be non-negative when DCFC_capable is TRUE."
                )

            if (
                ~(
                    (validated.loc[~dcfc_rows, "pack_voltage_at_peak_power_V"] == -1)
                    | (validated.loc[~dcfc_rows, "pack_voltage_at_peak_power_V"] >= 0)
                )
            ).any():
                raise EVTypesV2ValidationError(
                    "pack_voltage_at_peak_power_V must be -1 or non-negative when DCFC_capable is FALSE."
                )

    return validated.sort_values("vehicle_type").reset_index(drop=True)










##########################
###########################
############################
#############################
## CHARGER_TYPES validation ##
#############################
############################
###########################
##########################

def validate_charger_types_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
) -> pd.DataFrame:
    csv_name = Path(csv_path).name
    if csv_name != EXPECTED_CHARGER_TYPES_FILENAME:
        raise ChargerTypesValidationError(
            f"{CHARGER_TYPES_BASE_NAME} file must be named {EXPECTED_CHARGER_TYPES_FILENAME}. "
            f"Received: {csv_name}"
        )

    try:
        validated = _validate_dataframe_columns_helper(
            df,
            REQUIRED_CHARGER_TYPES_COLUMNS,
            OPTIONAL_CHARGER_TYPES_COLUMNS,
            NUMERIC_CHARGER_TYPES_COLUMNS,
            NONNEGATIVE_CHARGER_TYPES_COLUMNS,
            False, # <-- boolean value 'ok_to_be_empty' 
            "Charger types",
        )
    except ValueError as exc:
        raise ChargerTypesValidationError(str(exc)) from exc

    for col in ("charger_type", "charger_level", "charger_phase_connection"):
        validated[col] = validated[col].astype(str).str.strip()
        if (validated[col] == "").any():
            raise ChargerTypesValidationError(f"{col} cannot be blank.")

    duplicated_types = (
        validated.loc[validated["charger_type"].duplicated(), "charger_type"].unique().tolist()
    )
    if duplicated_types:
        raise ChargerTypesValidationError(
            f"charger_type values must be unique. Duplicate values: {duplicated_types}"
        )

    allowed_levels = {"L1", "L2", "DCFC"}
    unknown_levels = sorted(set(validated["charger_level"]) - allowed_levels)
    if unknown_levels:
        raise ChargerTypesValidationError(
            "charger_level must be one of L1, L2, or DCFC. "
            + "Received: "
            + ", ".join(unknown_levels)
        )

    phase_normalized = validated["charger_phase_connection"].str.lower()
    allowed_phase_connections = {"1", "3", "one", "three"}
    unknown_phase_connections = sorted(set(phase_normalized) - allowed_phase_connections)
    if unknown_phase_connections:
        raise ChargerTypesValidationError(
            "charger_phase_connection must be one of 1, 3, one, or three. "
            + "Received: "
            + ", ".join(unknown_phase_connections)
        )

    if (validated["AC/DC_power_limit_kW"] <= 0).any():
        raise ChargerTypesValidationError("AC/DC_power_limit_kW must contain values greater than 0.")

    dcfc_rows = validated["charger_level"] == "DCFC"
    if (validated.loc[dcfc_rows, "AC/DC_voltage_limits_V"] <= 0).any():
        raise ChargerTypesValidationError(
            "AC/DC_voltage_limits_V must be greater than 0 when charger_level is DCFC."
        )

    if (
        ~(
            (validated.loc[~dcfc_rows, "AC/DC_voltage_limits_V"] > 0)
            | (validated.loc[~dcfc_rows, "AC/DC_voltage_limits_V"] == -1)
        )
    ).any():
        raise ChargerTypesValidationError(
            "AC/DC_voltage_limits_V must be greater than 0 or -1 when charger_level is L1 or L2."
        )

    if (validated.loc[dcfc_rows, "AC/DC_current_limit_A"] <= 0).any():
        raise ChargerTypesValidationError(
            "AC/DC_current_limit_A must be greater than 0 when charger_level is DCFC."
        )

    if (
        ~(
            (validated.loc[~dcfc_rows, "AC/DC_current_limit_A"] > 0)
            | (validated.loc[~dcfc_rows, "AC/DC_current_limit_A"] == -1)
        )
    ).any():
        raise ChargerTypesValidationError(
            "AC/DC_current_limit_A must be greater than 0 or -1 when charger_level is L1 or L2."
        )

    if (validated["standby_real_power_kW"] < 0).any():
        raise ChargerTypesValidationError(
            "standby_real_power_kW must contain non-negative values only."
        )

    return validated.sort_values("charger_type").reset_index(drop=True)








###########################
############################
#############################
##############################
## FLEET_VEHICLES validation ##
##############################
#############################
############################
###########################

def validate_fleet_vehicles_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
) -> pd.DataFrame:
    csv_name = Path(csv_path).name
    if csv_name != EXPECTED_FLEET_VEHICLES_FILENAME:
        raise FleetVehiclesValidationError(
            f"{FLEET_VEHICLES_BASE_NAME} file must be named {EXPECTED_FLEET_VEHICLES_FILENAME}. "
            f"Received: {csv_name}"
        )

    try:
        validated = _validate_dataframe_columns_helper(
            df,
            REQUIRED_FLEET_VEHICLES_COLUMNS,
            OPTIONAL_FLEET_VEHICLES_COLUMNS,
            NUMERIC_FLEET_VEHICLES_COLUMNS,
            NONNEGATIVE_FLEET_VEHICLES_COLUMNS,
            False, # <-- boolean value 'ok_to_be_empty' 
            "Fleet vehicles",
        )
    except ValueError as exc:
        raise FleetVehiclesValidationError(str(exc)) from exc
    
    return validated







######################
#######################
########################
#########################
## LOCATIONS validation ##
#########################
########################
#######################
######################

def validate_locations_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
) -> pd.DataFrame:
    csv_name = Path(csv_path).name
    if csv_name != EXPECTED_LOCATIONS_FILENAME:
        raise LocationsValidationError(
            f"{LOCATIONS_BASE_NAME} file must be named {EXPECTED_LOCATIONS_FILENAME}. "
            f"Received: {csv_name}"
        )
    
    try:
        validated = _validate_dataframe_columns_helper(
            df,
            REQUIRED_LOCATIONS_COLUMNS,
            OPTIONAL_LOCATIONS_COLUMNS,
            NUMERIC_LOCATIONS_COLUMNS,
            NONNEGATIVE_LOCATIONS_COLUMNS,
            False, # <-- boolean value 'ok_to_be_empty' 
            "Locations",
        )
    except ValueError as exc:
        raise LocationsValidationError(str(exc)) from exc

    # Make sure all location ids are unique.
    for col in ["location_id"]:
        validated[col] = validated[col].astype(str).str.strip()
        if (validated[col] == "").any():
            raise LocationsValidationError(f"{col} cannot be blank.")
    duplicated_ids = (
        validated.loc[validated["location_id"].duplicated(), "location_id"].unique().tolist()
    )
    if duplicated_ids:
        raise LocationsValidationError(
            f"Error: location_id values must be unique. Duplicate ids: {duplicated_ids}"
        )

    # Make sure all lat and lon values are within the expected range.
    lons_list = validated["longitude"].to_list()
    lats_list = validated["latitude"].to_list()
    found_lon_lat_error = False
    for lon in lons_list:
        if( lon <= -180.0-1e-5 or lon >= 180.0+1e-5 ):
            found_lon_lat_error = True
    for lat in lats_list:
        if( lat < -90.0 or lat > 90.0 ):
            found_lon_lat_error = True
    if( found_lon_lat_error ):
        raise LocationsValidationError(
            "Error: Some longitude and latitude values are invalid. Values must be in ranges: lon: [-180,180], lat: (-90,90)"
        )
    
    ## Make sure no two locations are too close to each other.
    location_id_pairs_that_are_the_same_list = []
    location_ids_list = validated["location_id"].to_list()
    for i in range(0,len(lons_list)):
        for j in range(i+1,len(lons_list)):
            location_id_0 = location_ids_list[i]
            lon0 = lons_list[i]
            lat0 = lats_list[i]
            location_id_1 = location_ids_list[j]
            lon1 = lons_list[j]
            lat1 = lats_list[j]
            if( arcDistanceOnEarthSphere( lon0, lat0, lon1, lat1 ) < 0.01 ):
                location_id_pairs_that_are_the_same_list.append( (location_id_0,location_id_1) )
    if( len( location_id_pairs_that_are_the_same_list ) > 0 ):
        raise LocationsValidationError(
            "Error: Some pairs of location_ids are located too close to each other to be considered two different locations. "+ \
            "The rule is: location_ids must be located at least 0.01 miles away from each other. "+ \
            "Offending pairs: "+str(location_id_pairs_that_are_the_same_list)
        )
    
    return validated









#########################
############################
##############################
#################################
## STATION_LOCATIONS validation ##
#################################
##############################
############################
#########################

def validate_station_locations_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
) -> pd.DataFrame:
    csv_name = Path(csv_path).name
    if csv_name != EXPECTED_STATION_LOCATIONS_FILENAME:
        raise StationLocationsValidationError(
            f"{STATION_LOCATIONS_BASE_NAME} file must be named {EXPECTED_STATION_LOCATIONS_FILENAME}. "
            f"Received: {csv_name}"
        )
    
    try:
        validated = _validate_dataframe_columns_helper(
            df,
            REQUIRED_STATION_LOCATIONS_COLUMNS,
            OPTIONAL_STATION_LOCATIONS_COLUMNS,
            NUMERIC_STATION_LOCATIONS_COLUMNS,
            NONNEGATIVE_STATION_LOCATIONS_COLUMNS,
            False, # <-- boolean value 'ok_to_be_empty' 
            "Station_Locations",
        )
    except ValueError as exc:
        raise StationLocationsValidationError(str(exc)) from exc

    # Make sure all station ids are unique.
    for col in ["station_id"]:
        validated[col] = validated[col].astype(str).str.strip()
        if (validated[col] == "").any():
            raise StationLocationsValidationError(f"{col} cannot be blank.")
    duplicated_ids = (
        validated.loc[validated["station_id"].duplicated(), "station_id"].unique().tolist()
    )
    if duplicated_ids:
        raise StationLocationsValidationError(
            f"Error: station_id values must be unique. Duplicate ids: {duplicated_ids}"
        )
    
    return validated







##################
###################
####################
#####################
## TRIPS validation ##
#####################
####################
###################
##################

def validate_trips_dataframe(
    df: pd.DataFrame,
    valid_location_ids_set: set,
    csv_path: str | Path,
) -> pd.DataFrame:
    csv_name = Path(csv_path).name
    if csv_name != EXPECTED_TRIPS_FILENAME:
        raise TripsValidationError(
            f"{TRIPS_BASE_NAME} file must be named {EXPECTED_TRIPS_FILENAME}. "
            f"Received: {csv_name}"
        )
    
    try:
        validated = _validate_dataframe_columns_helper(
            df,
            REQUIRED_TRIPS_COLUMNS,
            OPTIONAL_TRIPS_COLUMNS,
            NUMERIC_TRIPS_COLUMNS,
            NONNEGATIVE_TRIPS_COLUMNS,
            False, # <-- boolean value 'ok_to_be_empty' 
            "Trips",
        )
    except ValueError as exc:
        raise TripsValidationError(str(exc)) from exc

    ## Verify the datetime columns are datetime columns
    departure_col = pd.to_datetime(validated["departure_time"], format="%m/%d/%Y %I:%M:%S %p", errors="coerce")
    arrival_col = pd.to_datetime(validated["arrival_time"], format="%m/%d/%Y %I:%M:%S %p", errors="coerce")
    
    # Check if all values are valid datetimes
    departure_all_valid = departure_col.notna().all()
    arrival_all_valid = arrival_col.notna().all()
    
    if( departure_all_valid and arrival_all_valid ):
        # Boolean Series: True where departure < arrival
        valid_order = departure_col < arrival_col
        all_good = valid_order.all()
        bad_lines_list = []
        if( not all_good ):
            for i in range(0,len(valid_order)):
                if( not valid_order[i] ):
                    print(i)
                    bad_lines_list.append(i+2)
            raise TripsValidationError(
                "Error: Some departure_time entries are not earlier than the corresponding arrival_time entry. bad_lines_list: "+str(bad_lines_list)
            )
    else:
        raise TripsValidationError(
            "Error: Some departure_time or arrival_time entries are not valid datetime entries."
        )
    
    # Loop over all location ids and verify that each is a valid id.
    invalid_ids = set()
    loc_id_col_names = ["departure_location_id","arrival_location_id"]
    valid_location_ids_set_forsureint = set([int(x) for x in valid_location_ids_set])
    for loc_id_col_name in loc_id_col_names:
        locslist = validated[loc_id_col_name].to_list()
        locslist_forsureint = [int(x) for x in locslist]
        for loc_id in locslist_forsureint:
            if( loc_id not in valid_location_ids_set_forsureint ):
                invalid_ids.add( loc_id )
    if( len(invalid_ids) > 0 ):
        err_str = "Error: Some listed location ids are not valid location ids. Invalid location ids: "+", ".join( [str(x) for x in invalid_ids] )
        raise TripsValidationError(err_str)
    
    return validated






###########################
############################
#############################
##############################
## DWELL_CHARGING validation ##
##############################
#############################
############################
###########################

def validate_dwell_charging_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
) -> pd.DataFrame:
    csv_name = Path(csv_path).name
    if csv_name != EXPECTED_DWELL_CHARGING_FILENAME:
        raise DwellChargingValidationError(
            f"{DWELL_CHARGING_BASE_NAME} file must be named {EXPECTED_DWELL_CHARGING_FILENAME}. "
            f"Received: {csv_name}"
        )

    try:
        validated = _validate_dataframe_columns_helper(
            df,
            REQUIRED_DWELL_CHARGING_COLUMNS,
            OPTIONAL_DWELL_CHARGING_COLUMNS,
            NUMERIC_DWELL_CHARGING_COLUMNS,
            NONNEGATIVE_DWELL_CHARGING_COLUMNS,
            True, # <-- boolean value 'ok_to_be_empty' 
            "Dwell charging",
        )
    except ValueError as exc:
        raise DwellChargingValidationError(str(exc)) from exc

    return validated






##############################
###############################
################################
#################################
## MIDROUTE_CHARGING validation ##
#################################
################################
###############################
##############################

def validate_midroute_charging_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
) -> pd.DataFrame:
    csv_name = Path(csv_path).name
    if csv_name != EXPECTED_MIDROUTE_CHARGING_FILENAME:
        raise MidrouteChargingValidationError(
            f"{MIDROUTE_CHARGING_BASE_NAME} file must be named {EXPECTED_MIDROUTE_CHARGING_FILENAME}. "
            f"Received: {csv_name}"
        )

    try:
        validated = _validate_dataframe_columns_helper(
            df,
            REQUIRED_MIDROUTE_CHARGING_COLUMNS,
            OPTIONAL_MIDROUTE_CHARGING_COLUMNS,
            NUMERIC_MIDROUTE_CHARGING_COLUMNS,
            NONNEGATIVE_MIDROUTE_CHARGING_COLUMNS,
            True, # <-- boolean value 'ok_to_be_empty' 
            "Midroute charging",
        )
    except ValueError as exc:
        raise MidrouteChargingValidationError(str(exc)) from exc

    return validated











####################################
####################################
#####################################
#####################################
## STATION_CONFIGURATION validation ##
#####################################
#####################################
####################################
###################################

def validate_station_configuration_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
    allowed_charger_types: Iterable[str],
) -> pd.DataFrame:
    if Path(csv_path).name != EXPECTED_STATION_CONFIGURATION_FILENAME:
        raise StationConfigurationValidationError(
            f"{STATION_CONFIGURATION_BASE_NAME} file must be named "
            f"{EXPECTED_STATION_CONFIGURATION_FILENAME}. "
            f"Received: {Path(csv_path).name}"
        )

    try:
        validated = _validate_dataframe_columns_helper(
            df,
            REQUIRED_STATION_CONFIGURATION_COLUMNS,
            OPTIONAL_STATION_CONFIGURATION_COLUMNS,
            NUMERIC_STATION_CONFIGURATION_COLUMNS,
            NONNEGATIVE_STATION_CONFIGURATION_COLUMNS,
            False, # <-- boolean value 'ok_to_be_empty' 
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








##########################
###########################
############################
#############################
## DWELL_EVENTS validation ##
#############################
############################
###########################
##########################

def validate_dwell_events_dataframe(
    df: pd.DataFrame,
    csv_path: str | Path,
    allowed_charger_ids: Iterable[int],
    allowed_ev_types: Iterable[str],
) -> pd.DataFrame:
    csv_name = Path(csv_path).name
    if csv_name != EXPECTED_DWELL_EVENTS_FILENAME:
        raise DwellEventsValidationError(
            f"{DWELL_EVENTS_BASE_NAME} file must be named {EXPECTED_DWELL_EVENTS_FILENAME}. "
            f"Received: {csv_name}"
        )

    try:
        validated = _validate_dataframe_columns_helper(
            df,
            REQUIRED_DWELL_EVENTS_COLUMNS,
            OPTIONAL_DWELL_EVENTS_COLUMNS,
            NUMERIC_DWELL_EVENTS_COLUMNS,
            NONNEGATIVE_DWELL_EVENTS_COLUMNS,
            False, # <-- boolean value 'ok_to_be_empty' 
            "Dwell events",
        )
    except ValueError as exc:
        raise DwellEventsValidationError(str(exc)) from exc

    for col in ("dwell_event_id", "charger_id", "vehicle_id"):
        try:
            validated[col] = _to_numeric(validated[col], col)
        except ValueError as exc:
            raise DwellEventsValidationError(str(exc)) from exc
        if not (validated[col] % 1 == 0).all():
            raise DwellEventsValidationError(f"{col} must contain whole numbers only.")
        validated[col] = validated[col].astype(int)
        if (validated[col] <= 0).any():
            raise DwellEventsValidationError(f"{col} must contain positive integers only.")

    validated["vehicle_type"] = (
        validated["vehicle_type"].astype(str).str.strip()
    )
    if (validated["vehicle_type"] == "").any():
        raise DwellEventsValidationError("vehicle_type cannot be blank.")

    duplicated_ids = (
        validated.loc[validated["dwell_event_id"].duplicated(), "dwell_event_id"]
        .unique()
        .tolist()
    )
    if duplicated_ids:
        raise DwellEventsValidationError(
            f"dwell_event_id values must be unique. Duplicate values: {duplicated_ids}"
        )

    if (validated["dwell_end_time_hrs"] <= validated["dwell_start_time_hrs"]).any():
        raise DwellEventsValidationError(
            "dwell_end_time_hrs must be greater than dwell_start_time_hrs."
        )

    for col in ("arrival_SOC_percent", "departure_SOC_percent"):
        epsilon = 1e-8
        if ((validated[col] < 0.0-epsilon) | (validated[col] > 100.0+epsilon)).any():
            for kk,x in enumerate(validated[col]):
                if( x < 0.0-epsilon or x > 100.0+epsilon ):
                    print( "Column '"+str(col)+"' value on row index "+str(kk)+" not between 0 and 100: ", x )
            raise DwellEventsValidationError(f"{col} must contain values between 0 and 100.")

    if (validated["departure_SOC_percent"] < validated["arrival_SOC_percent"]).any():
        raise DwellEventsValidationError(
            "departure_SOC_percent must be greater than or equal to arrival_SOC_percent."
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
    unknown_ev_types = sorted(set(validated["vehicle_type"]) - allowed_ev_types_set)
    if unknown_ev_types:
        raise DwellEventsValidationError(
            "vehicle_type contains values not found in electric vehicle types data: "
            + ", ".join(unknown_ev_types)
        )

    return validated.sort_values("dwell_event_id").reset_index(drop=True)











