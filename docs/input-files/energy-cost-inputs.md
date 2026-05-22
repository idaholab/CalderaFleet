# Energy Cost Inputs

The power demand and energy cost workflow uses an Excel workbook with four sheets in a fixed order:

1. `Electric_Vehicle_Types`
2. `Charger_Types`
3. `Station_Configuration`
4. `Dwell_Events`

If the sheets are missing or out of order, validation fails before simulation starts.

## Required Sheets

### `Electric_Vehicle_Types`

| Column name                  | Requirement          | Data type               | Description                   |
|:-----------------------------|:---------------------|:-----------------------:|:------------------------------|
| `vehicle_type`               | Required             |  string                 |  Vehicle type name referenced by fleet vehicles.                     |
| `battery_size_kWh`           | Required             |  float                  |  Battery capacity in kWh. |
| `efficiency_miles_per_kWh`   | Required             |  float                  |  Vehicle efficiency in miles per kWh.        |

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

### `Station_Configuration`

| Column name | Requirement | Data type | Description |
|:------------|:------------------|:---------:|:------------|
| `charger_id`   | Required | integer | Unique charger identifier. |
| `charger_type` | Required | string | Charger type from `Charger_Types`. |
| `station_id`   | Required | integer |  Station identifier. |

### `Dwell_Events`

| Column name | Requirement | Data type | Description |
|:------------|:------------------|:---------:|:------------|
| `dwell_event_id`          | Required | integer  | Unique dwell event identifier. |
| `charger_id`              | Required | string   | Charger assigned to the dwell event.  |
| `vehicle_id`              | Required | integer  |  Vehicle identifier.  |
| `vehicle_type`            | Required | string   |  Vehicle type from `Electric_Vehicle_Types`. |
| `dwell_start_time_hrs`    | Required | float    | Dwell start time in hours.  |
| `dwell_end_time_hrs`      | Required | float    |  Dwell end time in hours.  |
| `arrival_soc_ratio`       | Required | float    |  Arrival state of charge as a ratio from 0 to 1. |
| `departure_soc_ratio`     | Required | float    | Target departure state of charge as a ratio from 0 to 1. |