<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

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

Please see the Input Files section for more details on the specific format of these sheets and the required data columns.

## Basic Procedure

1. Open CalderaFleet and select **Fleet Route Viability Analysis**.
2. Upload the route analysis workbook when prompted.
3. Review validation messages and correct the workbook if required.
4. Select the map data and simulation settings requested by the workflow.
5. Run the analysis.
6. Review route completion, state of charge, charging needs, and generated output files.

## Outputs

The workflow produces Caldera CDM output files and route analysis summaries.
It can also prepare output data for the power demand and cost workflow, including an ICM input workbook.

## Notes

If validation fails, the message usually identifies the sheet or column that needs attention. Fix the workbook, then upload it again.

## Features

After the input file is loaded, a map that shows all the locations in the input file will be visible.
The user has options to show different types of locations, including locations with mid-route charging or locations with dwell charging.

A view of all the input data is available underneath the locations map.
To see the contents of an input file, put a checkmark next to the corresponding option.

The Inputs Adjustment section allows the user to quickly adjust particular details of the inputs for rapid re-adjustment and re-run of the simulation to hone the ideal fleet details.
Under the Inputs Adjustment heading is a drop-down menu that lets the user choose which detail to modify.
After the input value is set, the change will be reflected in the view of the input data above.
Note that these changes are only for the current CalderaFleet session and do not modify the original input files.

Once the simulation is run, the user will see several plots and graphs showing details of the results.
This includes a bar-chart showing the state of charge (SOC) of the battery of each vehicle at the end of the simulation, 
a plot showing the SOC of each vehicle as a function of time,
and another plot showing the SOC of each vehicle as a function of distance.
Vehicles that completed their routes are labeled on the bar-chart as Complete.
If a vehicle didn't have time to finish its route during the period of the simulation, it will be marked as Incomplete.
Vehicles that become stranded due to low battery energy are labeled as Stranded.
The unit of the time axis can be changed to fit the user's needs from days, hours, minutes, or seconds.
The user has the option to filter these results to only show the results for certain categories of vehicles or for specific vehicles.
After the filter selection is set, only the selected vehicles will show on the bar chart and SOC plots.
At the bottom of the page the Route Details section allows the user to see the raw leg-by-leg details of a specific vehicle's route,
including the distances traveled for each leg, the battery state of charge at the end of each leg, and the details of each charge event.

If the user wishes to download the outputs for further inspection or modification, press the
"Prepare Results Data for Download.." button, and then the "Click here to download simulation results data" button.
