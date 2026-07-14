# Input Excel File Format Overview

CalderaFleet requires the user to input data in an Excel file format.  The user must assemble the data about their fleet of vehicles as an Excel file with several sheets that have specific names, and specific columns.

## Input for Fleet Route Viability Analysis
### Excel spreadsheet with multiple sheets

| Sheet name                  | Requirement          | Description                   |
|:----------------------------|:---------------------|:------------------------------|
| `Electric_Vehicle_Types`    |   Required           | The details of each type of electric vehicle.                   |
| `Charger_Types`             |   Optional           | The details of each type of charger (sometimes called EVSE, or Electric Vehicle Charging Equipment). If not included, then default charger types will be used. |
| `Fleet_Vehicles`            |   Required           | The vehicles in the fleet, including specifying each vehicle's type and initial battery state-of-charge.                   |
| `Locations`                 |   Required           | The list of locations where vehicles travel to or from along their routes.                   |
| `Trips`                     |   Required           | The details of each vehicle's trips as they travel along their routes. For each trip, a vehicle travels from one location to another.              |
| `Dwell_Charging`            |   Optional           | The list of locations where EVs can charge while they dwell (and stay plugged-in for the duration of the dwell period, longer than it takes to actually charge.)                   |
| `Midroute_Charging`         |   Optional           | The list of locations where EVs can stop along-the-way to charge if required, but are required to un-plug as soon as the charge event completes.                   |


## Input for Power Demand Profile and Energy Cost Anslysis
### Excel spreadsheet with multiple sheets

| Sheet name                  | Requirement          | Description                   |
|:----------------------------|:---------------------|:------------------------------|
| `Electric_Vehicle_Types`    |   Required           | The details of each type of electric vehicle.                    |
| `Charger_Types`             |   Optional           | The details of each type of charger (sometimes called EVSE, or Electric Vehicle Charging Equipment). If not included, then default charger types will be used.  |
| `Station_Configuration`     |   Required           | The specific configuration of each charging station, including assigning types and ids to each charging port at each station.          |
| `Dwell_Events`              |   Required           | The details of each dwell event where an EV was plugged-in and charging during its dwell period.                   |
| `Locations`                 |   Optional           | The list of locations where stations may be located. |
| `Stations_Locations`        |   Optional           | The location where each station is located, and the type of station. |

