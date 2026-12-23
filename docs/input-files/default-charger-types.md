<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# Default Charger Types

The following charger types are used if the `Charger_Types` sheet is not included. If this is the case,
please be sure to reference one of these types in other sheets that specify the charger type.

| `charger_type` | `charger_level` | `charger_phase_connection` | `AC/DC_power_limit_kW` | `AC/DC_voltage_limits_V` | `AC/DC_current_limit_A` | `standby_real_power_kW` | `standby_reactive_power_kVAR` |
|:----------|:-----------|:----------------------|---------------------:|-----------------------:|----------------------:|----------------------:|----------------------------:|
| L1_1440W | L1 | 1 | 1.289338 | -1 | -1 | 0 | 0 |
| L2_3600W | L2 | 1 | 3.30192 | -1 | -1 | 0 | 0 |
| L2_7200W | L2 | 1 | 6.624 | -1 | -1 | 0 | 0 |
| L2_9600W | L2 | 1 | 8.832 | -1 | -1 | 0 | 0 |
| L2_11520W | L2 | 1 | 10.5984 | -1 | -1 | 0 | 0 |
| L2_17280W | L2 | 1 | 15.8976 | -1 | -1 | 0 | 0 |
| dcfc_50kW | DCFC | 3 | 50 | 500 | 125 | 0.1 | -0.59 |
| xfc_150kW | DCFC | 3 | 150 | 882.3529412 | 170 | 0.17 | -0.445 |
| xfc_250kW | DCFC | 3 | 250 | 920 | 500 | 0.17 | -0.445 |
| xfc_350kW | DCFC | 3 | 350 | 700 | 500 | 0.17 | -0.445 |
| xfc_500kW | DCFC | 3 | 500 | 1000 | 500 | 0.2 | -0.03 |
| xfc_1000kW | DCFC | 3 | 1000 | 1365.001365 | 732.6 | 0.05 | -0.03 |
| xfc_2000kW | DCFC | 3 | 2000 | 1363.636705 | 1466.6663 | 0.2 | -0.03 |
| xfc_3000kW | DCFC | 3 | 3000 | 1363.636364 | 2200 | 0.2 | -0.03 |

