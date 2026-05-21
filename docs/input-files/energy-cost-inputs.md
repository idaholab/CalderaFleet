# Energy Cost Inputs

The power demand and energy cost workflow uses an Excel workbook with four sheets in a fixed order:

1. `Electric_Vehicle_Types`
2. `Charger_Types`
3. `Station_Configuration`
4. `Dwell_Events`

If the sheets are missing or out of order, validation fails before simulation starts.

## `Electric_Vehicle_Types`

Required columns:

| Column | Description |
| --- | --- |
| `vehicle_type` | Vehicle type name. |
| `battery_size_kWh` | Battery capacity in kWh. |
| `efficiency_miles_per_kWh` | Vehicle efficiency in miles per kWh. |

## `Charger_Types`

Required columns:

| Column | Description |
| --- | --- |
| `charger_type` | Charger type name. |
| `charger_level` | Charger level. |
| `charger_phase_connection` | Electrical phase connection. |
| `AC/DC_power_limit_kW` | Charger power limit in kW. |
| `AC/DC_voltage_limits_V` | Voltage limit in V. |
| `AC/DC_current_limit_A` | Current limit in A. |
| `standby_real_power_kW` | Standby real power in kW. |
| `standby_reactive_power_kVAR` | Standby reactive power in kVAR. |

## `Station_Configuration`

Required columns:

| Column | Description |
| --- | --- |
| `charger_id` | Unique charger identifier. |
| `charger_type` | Charger type from `Charger_Types`. |
| `station_id` | Station identifier. |

## `Dwell_Events`

Required columns:

| Column | Description |
| --- | --- |
| `dwell_event_id` | Unique dwell event identifier. |
| `charger_id` | Charger assigned to the dwell event. |
| `vehicle_id` | Vehicle identifier. |
| `vehicle_type` | Vehicle type from `Electric_Vehicle_Types`. |
| `dwell_start_time_hrs` | Dwell start time in hours. |
| `dwell_end_time_hrs` | Dwell end time in hours. |
| `arrival_soc_ratio` | Arrival state of charge as a ratio from 0 to 1. |
| `departure_soc_ratio` | Target departure state of charge as a ratio from 0 to 1. |
