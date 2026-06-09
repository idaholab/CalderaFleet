# Fleet Route Viability Analysis

Use this workflow to evaluate whether a fleet can complete planned trips with the available vehicles, route plan, locations, and charging infrastructure.

## Inputs

The workflow accepts a user-friendly Excel workbook with these required and optional sheets.

Required sheets:

| Sheet | Purpose |
| --- | --- |
| `Electric_Vehicle_Types` | Defines vehicle type battery capacity and efficiency. |
| `Fleet_Vehicles` | Defines the vehicles in the fleet and their starting and target state of charge. |
| `Locations` | Defines route and charging locations with latitude and longitude. |
| `Trips` | Defines vehicle trips between locations. |

Optional sheets:

| Sheet | Purpose |
| --- | --- |
| `Charger_Types` | Defines charger power, voltage, current, and standby power values. If not included, then default charger types will be used. |
| `Dwell_Charging` | Defines charging available while vehicles dwell at locations. |
| `Midroute_Charging` | Defines charging available during route execution. |

## Basic Procedure

1. Open CalderaFleet and select **Fleet Route Viability Analysis**.
2. Upload the route analysis workbook when prompted.
3. Review validation messages and correct the workbook if required.
4. Select the map data and simulation settings requested by the workflow.
5. Run the analysis.
6. Review route completion, state of charge, charging needs, and generated output files.

## Outputs

The workflow produces Caldera CDM output files and route analysis summaries. It can also prepare output data for the power demand and cost workflow, including an ICM input workbook.

## Notes

If validation fails, the message usually identifies the sheet or column that needs attention. Fix the workbook, then upload it again.
