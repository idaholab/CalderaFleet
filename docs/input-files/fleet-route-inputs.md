# Fleet Route Inputs

The fleet route workflow uses a user-friendly workbook with required and optional sheets.

## Required Sheets

### `Electric_Vehicle_Types`

Required columns:

| Column | Description |
| --- | --- |
| `vehicle_type` | Vehicle type name referenced by fleet vehicles. |
| `battery_size_kWh` | Battery capacity in kWh. |
| `efficiency_miles_per_kWh` | Vehicle efficiency in miles per kWh. |

### `Fleet_Vehicles`

Required columns:

| Column | Description |
| --- | --- |
| `vehicle_id` | Unique vehicle identifier. |
| `vehicle_type` | Vehicle type from `Electric_Vehicle_Types`. |
| `start_SOC_percent` | Starting battery state of charge in percent. |
| `target_end_SOC_percent` | Target final battery state of charge in percent. |

### `Locations`

Required columns:

| Column | Description |
| --- | --- |
| `location_id` | Unique location identifier. |
| `latitude` | Latitude in decimal degrees. |
| `longitude` | Longitude in decimal degrees. |
| `short_description` | Short display label for the location. |
| `long_description` | Longer description for the location. |

### `Trips`

Required columns:

| Column | Description |
| --- | --- |
| `vehicle_id` | Vehicle assigned to the trip. |
| `departure_location_id` | Origin location. |
| `departure_time` | Trip departure time. |
| `arrival_location_id` | Destination location. |
| `arrival_time` | Trip arrival time. |

## Optional Sheets

### `Charger_Types`

Required columns when present:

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

### `Dwell_Charging` and `Midroute_Charging`

Required columns when present:

| Column | Description |
| --- | --- |
| `location_id` | Location where charging is available. |
| `charger_type` | Charger type available at that location. |
| `number_of_ports` | Number of charging ports. |
