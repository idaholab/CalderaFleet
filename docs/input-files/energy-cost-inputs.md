<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# Energy Cost Inputs

The power demand and energy cost workflow uses an Excel workbook with the following required and optional sheets:

1. `Electric_Vehicle_Types` (Required)
2. `Charger_Types` (Optional)
3. `Station_Configuration` (Required)
4. `Dwell_Events` (Required)
5. `Locations` (Optional)
6. `Station_Locations` (Optional)

If the required sheets are missing, then validation fails before the simulation starts.

## Required Sheets

### `Electric_Vehicle_Types`

| Column name                  | Requirement          | Data type               | Description                   |
|:-----------------------------|:---------------------|:-----------------------:|:------------------------------|
| `vehicle_type`               | Required             |  string                 |  Vehicle type name referenced by fleet vehicles.                     |
| `battery_size_kWh`           | Required             |  float                  |  Battery capacity in kWh. |
| `efficiency_miles_per_kWh`   | Required             |  float                  |  Vehicle efficiency in miles per kWh.        |

### `Station_Configuration`

| Column name    | Requirement | Data type | Description |
|:---------------|:------------|:---------:|:------------|
| `charger_id`   | Required    | integer   | Unique charger identifier. |
| `charger_type` | Required    | string    | Charger type from `Charger_Types`. |
| `station_id`   | Required    | integer   | Station identifier. |

### `Dwell_Events`

| Column name               | Requirement  | Data type             | Description |
|:--------------------------|:-------------|:---------------------:|:------------|
| `dwell_event_id`          | Required     | integer               | Unique dwell event identifier. |
| `charger_id`              | Required     | string                | Charger assigned to the dwell event.  |
| `vehicle_id`              | Required     | integer               | Vehicle identifier.  |
| `vehicle_type`            | Required     | string                | Vehicle type from `Electric_Vehicle_Types`. |
| `dwell_start_time`        | Required     | Date/Time (Timestamp) | Dwell start time, as an Excel Date/Time (Timestamp).  |
| `dwell_end_time`          | Required     | Date/Time (Timestamp) | Dwell end time, as an Excel Date/Time (Timestamp).  |
| `arrival_SOC_percent`     | Required     | float                 | Arrival state of charge as a percent (Value between 0.0 and 100.0). |
| `departure_SOC_percent`   | Required     | float                 | Departure state of charge as a percent (Value between 0.0 and 100.0). |


## Optional Sheets

### `Charger_Types`

The `Charger_Types` sheet details of each type of charger (sometimes called EVSE, or Electric Vehicle Charging Equipment). If not included, then default charger types will be used.

| Column name                      | Requirement       | Data type | Description |
|:---------------------------------|:------------------|:---------:|:------------|
| `charger_type`                   | Required          |  string   |  Charger type name (identifier).                       |
| `charger_level`                  | Required          |  string   |  Charger level. One of "L1", "L2", or "DCFC"           |
| `charger_phase_connection`       | Required          |  integer  |  Electrical phase connection. Usually 1 for L1 and L2 chargers, and 3 for DCFC  |
| `AC/DC_power_limit_kW`           | Required          |  float    |  Charger power limit in kW.                            |
| `AC/DC_voltage_limits_V`         | Required          |  float    |  Voltage limit in V.                                   |
| `AC/DC_current_limit_A`          | Required          |  float    |  Current limit in A.                                   |
| `standby_real_power_kW`          | Required          |  float    |  Standby real power in kW.                             |
| `standby_reactive_power_kVAR`    | Required          |  float    |  Standby reactive power in kVAR.                       |

### `Locations`

The `Locations` and `Station_Locations` sheets are optional, but if included provide additional description
adjacent to Station Id labels to help identify and differentiate the stations
based on their locations and location descriptions.

| Column name         | Requirement | Data type | Description |
|:--------------------|:------------|:---------:|:------------|
| `location_id`       | Required    | integer   | Unique location identifier. |
| `latitude`          | Required    | float     | Latitude in decimal degrees. |
| `longitude`         | Required    | float     | Longitude in decimal degrees. |
| `short_description` | Required    | string    | Short display label for the location. |
| `long_description`  | Required    | string    | Longer description for the location. |

### `Station_Locations`

The `Locations` and `Station_Locations` sheets are optional, but if included provide additional description
adjacent to Station Id labels to help identify and differentiate the stations
based on their locations and location descriptions.

| Column name      | Requirement | Data type | Description |
|:-----------------|:------------|:---------:|:------------|
| `station_id`     | Required    | integer   | Unique station identifier. |
| `location_id`    | Required    | integer   | Location identifier of the location where the station is located. |
| `station_type`   | Required    | string    | The type of station: either `dwell` or `midroute`. |


