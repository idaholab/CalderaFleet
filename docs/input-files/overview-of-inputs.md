<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# Input Excel File Format Overview

CalderaFleet requires the user to input data in an Excel file format.  The user must assemble the data about their fleet of vehicles as an Excel file with several sheets that have specific names, and specific columns.

## Input for Fleet Route Viability Analysis
### Excel spreadsheet with multiple sheets

| Sheet name                  | Requirement          | Description                   |
|:----------------------------|:---------------------|:------------------------------|
| `Electric_Vehicle_Types`    |   Required           | The details of each type of electric vehicle.                   |
| `Charger_Types`             |   Optional           | The details of each type of charger (sometimes called EVSE, or Electric Vehicle Charging Equipment). If this sheet is not included, then there are default charger types that the user can select from. |
| `Fleet_Vehicles`            |   Required           | The vehicles in the fleet, including specifying each vehicle's type and initial battery state-of-charge.                   |
| `Locations`                 |   Required           | The list of all locations where vehicles travel to or from along their routes, as well as all possible midroute-charging locations.                   |
| `Trips`                     |   Required           | The details of each vehicle's trips as they travel along their routes. For each trip, a vehicle travels from one location to another, with a specific departure and arrival time.              |
| `Dwell_Charging`            |   Optional           | The list of locations where vehicles can charge while they dwell. Dwell-charging locations allow vehicles to stay plugged-in for the duration of the dwell period, if a port is available, even if it's longer than it takes the vehicle to charge. This allows smart-charge management (SCM) strategies to be employed at these locations.                |
| `Midroute_Charging`         |   Optional           | The list of locations where vehicles can stop along-the-way to charge if required. The CalderaFleet simulation algorithm automatically re-routes vehicles to charge at midroute charging stations when it is required to complete their route, deviating from the scheduled route before continuing. Charge events at midroute-charging stations are scheduled to only last as long as is necessary and then immediately unplug to allow other vehicles to charge.               |


## Input for Power Demand Profile and Energy Cost Analysis
### Excel spreadsheet with multiple sheets

| Sheet name                  | Requirement          | Description                   |
|:----------------------------|:---------------------|:------------------------------|
| `Electric_Vehicle_Types`    |   Required           | The details of each type of electric vehicle.                    |
| `Charger_Types`             |   Optional           | The details of each type of charger (sometimes called EVSE, or Electric Vehicle Charging Equipment). If this sheet is not included, then there are default charger types that the user can select from.  |
| `Station_Configuration`     |   Required           | The specific configuration of each charging station, including assigning types and ids to each charging port at each station.          |
| `Dwell_Events`              |   Required           | The details of each dwell event where an EV was plugged-in and charging during its dwell period.                   |
| `Locations`                 |   Optional           | The list of locations where stations may be located. |
| `Stations_Locations`        |   Optional           | The location where each station is located, and the type of station. |

