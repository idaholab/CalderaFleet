<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# Fleet Route Inputs

The fleet route workflow uses a user-friendly workbook with the following required and optional sheets:

1. `Electric_Vehicle_Types` (Required)
2. `Charger_Types` (Optional)
3. `Fleet_Vehicles` (Required)
4. `Locations` (Required)
5. `Trips` (Required)
6. `Dwell_Charging` (Optional)
7. `Midroute_Charging` (Optional)

If the required sheets are missing, then validation fails before the simulation starts.


## Required Sheets

### `Electric_Vehicle_Types`

| Column name                  | Requirement          | Data type               | Description                   |
|:-----------------------------|:---------------------|:-----------------------:|:------------------------------|
| `vehicle_type`               | Required             |  string                 |  Vehicle type name referenced by fleet vehicles.                     |
| `battery_size_kWh`           | Required             |  float                  |  Battery capacity in kWh. |
| `efficiency_miles_per_kWh`   | Required             |  float                  |  Vehicle efficiency in miles per kWh.        |

### `Fleet_Vehicles`

| Column name | Requirement | Data type | Description |
|:------------|:------------------|:---------:|:------------|
| `vehicle_id` | Required | string | Unique vehicle identifier. |
| `vehicle_type` | Required | string | Vehicle type from `Electric_Vehicle_Types`. |
| `start_SOC_percent` | Required | float | The starting battery state-of-charge at the start of the simulation. (Value between 0.0 and 100.0) |
| `target_end_SOC_percent` | Optional | float | The minimum desired battery state-of-charge at the end of the simulation. The simulation will seek to ensure, if possible, that the vehicle arrives at its final destination with greater than or equal to this battery state-of-charge. (Value between 0.0 and 100.0) |

### `Locations`

| Column name | Requirement | Data type | Description |
|:------------|:------------------|:---------:|:------------|
| `location_id` | Required | integer | Unique location identifier. |
| `latitude` | Required | float | Latitude in decimal degrees. |
| `longitude` | Required | float | Longitude in decimal degrees. |
| `short_description` | Required | string | Short display label for the location. |
| `long_description` | Required | string | Longer description for the location. |


### `Trips`

| Column name              | Requirement | Data type             | Description |
|:-------------------------|:------------|:---------------------:|:------------|
| `vehicle_id`             | Required    | integer               | Vehicle assigned to the trip. |
| `departure_location_id`  | Required    | integer               | Origin location. |
| `departure_time`         | Required    | Date/Time (Timestamp) | Trip departure time, as an Excel Date/Time (Timestamp). |
| `arrival_location_id`    | Required    | integer               | Destination location. |
| `arrival_time`           | Required    | Date/Time (Timestamp) | Trip arrival time, as an Excel Date/Time (Timestamp). |


## Optional Sheets

### `Charger_Types`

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

### `Dwell_Charging` and `Midroute_Charging`

| Column name | Requirement | Data type | Description |
|:------------|:------------------|:---------:|:------------|
| `location_id` | Required | integer | Location where charging is available. |
| `charger_type` | Required | string | Charger type available at that location. |
| `number_of_ports` | Required | integer | Number of charging ports. |
