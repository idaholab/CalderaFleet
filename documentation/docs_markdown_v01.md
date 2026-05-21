# CalderaFleet Documentation

CalderaFleet is a software tool that allows fleet planners, infrastructure planners, operations analysts, or utility/grid analysts to assess the needs of a fleet of electric vehicles, including assessing when and where to charge, and the power and costs requirements for charging.

## System Requirements

CalderaFleet runs locally on a user's computer using a platform called Docker, which can be downloaded and installed here: [Docker](https://www.docker.com/).  Once installed, the CalderaFleet application runs inside a containerized linux environment hosted by Docker, and is accessed via a web browser.  In order to ensure the application works as intended, the following system requirements are suggested:

### General requirements
- Microsoft Windows, macOS, or Linux
- More than 20 GB of free hard drive space
- Minimum 8 GB of RAM. (Ideally 16 GB or 32 GB or more.)
- Docker Desktop
- In Microsoft Windows, WSL is required for Docker Desktop to work.

## Install Instructions

Install instructions for Windows and Mac are described as follows.

### Microsoft Windows
- Go to https://www.docker.com/ to download and install Docker
- Open Docker Desktop for the first time, ensure WSL is installed, and keep Docker Desktop open to ensure the docker daemon is running.
- Open Windows Powershell
- Run the following command in the Powershell window:
    - `docker pull containers.github.inl.gov/caldera/calderafleet:latest`

### macOS
- Go to https://www.docker.com/ to download and install Docker
- Open Docker Desktop for the first time to ensure it works, and keep Docker Desktop open to ensure the docker daemon is running.
- Open a Terminal window. The Terminal application is usually located in /Applications/Utilities.
- Run the following command in the Terminal window:
    - `docker pull containers.github.inl.gov/caldera/calderafleet:latest`

## User Stories

### User Personas:
- **Fleet Planner**: Designs fleets, itineraries, charging strategy
- **Infrastructure Planner**: Decides where chargers go, how many, and what power level
- **Utility / Grid Analyst**: Cares about power profiles, peaks, managed vs unmanaged load
- **Operations Analyst**: Cares about cost of operations and comparing costs

## Input Excel File Format

CalderaFleet reqires the user to input data in a particular format.  The user must assemble the data about their fleet of vehicles as an Excel file with several sheets that have specific names, and specific columns.

### Input for Fleet Route Viability Analysis
#### Excel spreadsheet with multiple sheets

| Sheet name                  | Requirement          | Description                   |
|:----------------------------|:---------------------|:------------------------------|
| `Electric_Vehicle_Types`    |   Required           | description                   |
| `Charger_Types`             |   Optional           | If not included, then default charger types will be used. |
| `Fleet_Vehicles`            |   Required           | description                   |
| `Locations`                 |   Required           | description                   |
| `Trips`                     |   Required           | description                   |
| `Dwell_Charging`            |   Optional           | description                   |
| `Midroute_Charging`         |   Optional           | description                   |


### Input for Power Demand Profile and Energy Cost Anslysis
#### Excel spreadsheet with multiple sheets

| Sheet name                  | Requirement          | Description                   |
|:----------------------------|:---------------------|:------------------------------|
| `Electric_Vehicle_Types`    |   Required           | description                   |
| `Charger_Types`             |   Required           | description                   |
| `Station_Configuration`     |   Required           | description                   |
| `Dwell_Events`              |   Required           | description                   |



### Definition of Each Sheet (some sheets are shared between the two input files)

#### Electric_Vehicle_Types

| Column name                  | Requirement          | Data type               | Description                   |
|:-----------------------------|:---------------------|:-----------------------:|:------------------------------|
| `vehicle_type`               | Required             |  string                 |  The identifier of the vehicle type                     |
| `battery_size_kWh`           | Required             |  float                  |  The size (or capacity) of the vehicle's battery in kWh |
| `efficiency_miles_per_kWh`   | Required             |  float                  |  The efficiency of the vehicle in miles-per-kWh.        |





#### Charger_Types

| Column name                      | Requirement       | Data type | Description |
|:---------------------------------|:------------------|:---------:|:------------|
| `charger_type`                   | Required          |  string   |  The identifier of the charger type (or, EVSE type)   |
| `charger_level`                  | Required          |  string   |  This value is one of "L1", "L2", or "DCFC"           |
| `charger_phase_connection`       | Required          |  integer  |  Usually 1 for L1 and L2 chargers, and 3 for DCFC     |
| `AC/DC_power_limit_kW`           | Required          |  float    |  The identifier of the vehicle type                   |
| `AC/DC_voltage_limits_V`         | Required          |  float    |  The identifier of the vehicle type                   |
| `AC/DC_current_limit_A`          | Required          |  float    |  The identifier of the vehicle type                   |
| `standby_real_power_kW`          | Required          |  float    |  The identifier of the vehicle type                   |
| `standby_reactive_power_kVAR`    | Required          |  float    |  The identifier of the vehicle type                   |






#### Fleet_Vehicles

| Column name | Requirement | Data type | Description |
|:------------|:------------------|:---------:|:------------|
| `vehicle_id` | Required | datetype | descripton |
| `vehicle_type` | Required | datetype | descripton |
| `start_SOC_percent` | Required | float | The starting SOC of the vehicle's battery at the start of the simulation. (Value between 0.0 and 100.0) |
| `target_end_SOC_percent` | Optional | float | The minimum desired battery SOC at the end of the simulation. The simulation will seek to ensure, if possible, that the vehicle arrives at its final destination with greater than or equal to this battery SOC level. (Value between 0.0 and 100.0) |





#### Locations

| Column name | Requirement | Data type | Description |
|:------------|:------------------|:---------:|:------------|
| `location_id` | Required | datetype | descripton |
| `latitude` | Required | datetype | descripton |
| `longitude` | Required | datetype | descripton |
| `short_description` | Required | datetype | descripton |
| `long_description` | Required | datetype | descripton |






#### Trips
##### Columns:

| Column name | Requirement | Data type | Description |
|:------------|:------------------|:---------:|:------------|
| `vehicle_id` | Required | datetype | descripton |
| `departure_location_id` | Required | datetype | descripton |
| `departure_time` | Required | datetype | descripton |
| `arrival_location_id` | Required | datetype | descripton |
| `arrival_time` | Required | datetype | descripton |




#### Dwell_Charging

| Column name | Requirement | Data type | Description |
|:------------|:------------------|:---------:|:------------|
| `location_id` | Required | datetype | descripton |
| `charger_type` | Required | datetype | descripton |
| `number_of_ports` | Required | datetype | descripton |





#### Midroute_Charging

| Column name | Requirement | Data type | Description |
|:------------|:------------------|:---------:|:------------|
| `location_id` | Required | datetype | descripton |
| `charger_type` | Required | datetype | descripton |
| `number_of_ports` | Required | datetype | descripton |




#### Station_Configuration

| Column name | Requirement | Data type | Description |
|:------------|:------------------|:---------:|:------------|
| `charger_id` | Required | datetype | descripton |
| `charger_type` | Required | datetype | descripton |
| `station_id` | Required | datetype | descripton |




#### Dwell_Events

| Column name | Requirement | Data type | Description |
|:------------|:------------------|:---------:|:------------|
| `dwell_event_id` | reqlevel | datetype | descripton |
| `charger_id` | reqlevel | datetype | descripton |
| `vehicle_id` | reqlevel | datetype | descripton |
| `vehicle_type` | reqlevel | datetype | descripton |
| `dwell_start_time_hrs` | reqlevel | datetype | descripton |
| `dwell_end_time_hrs` | reqlevel | datetype | descripton |
| `arrival_soc_ratio` | reqlevel | datetype | descripton |
| `departure_soc_ratio` | reqlevel | datetype | descripton |



### Default Charger Types (EVSE Types)

The following charger types (sometimes referred to as EVSE types) are used if the Charger_types sheet is not included. If this is the case,
please be sure to reference one of these types in other sheets that specify the charger type.

| charger_type | charger_level | charger_phase_connection | AC/DC_power_limit_kW | AC/DC_voltage_limits_V | AC/DC_current_limit_A | standby_real_power_kW | standby_reactive_power_kVAR |
|:----------|:-----------|:----------------------|---------------------:|-----------------------:|----------------------:|----------------------:|----------------------------:|
| L1_1440 | L1 | 1 | 1.289338 | -1 | -1 | 0 | 0 |
| L2_3600 | L2 | 1 | 3.30192 | -1 | -1 | 0 | 0 |
| L2_7200 | L2 | 1 | 6.624 | -1 | -1 | 0 | 0 |
| L2_9600 | L2 | 1 | 8.832 | -1 | -1 | 0 | 0 |
| L2_11520 | L2 | 1 | 10.5984 | -1 | -1 | 0 | 0 |
| L2_17280 | L2 | 1 | 15.8976 | -1 | -1 | 0 | 0 |
| dcfc_50 | DCFC | 3 | 50 | 500 | 125 | 0.1 | -0.59 |
| xfc_150 | DCFC | 3 | 150 | 882.3529412 | 170 | 0.17 | -0.445 |
| xfc_250 | DCFC | 3 | 250 | 920 | 500 | 0.17 | -0.445 |
| xfc_350 | DCFC | 3 | 350 | 700 | 500 | 0.17 | -0.445 |
| xfc_500kW | DCFC | 3 | 500 | 1000 | 500 | 0.2 | -0.03 |
| xfc_1000kW | DCFC | 3 | 1000 | 1365.001365 | 732.6 | 0.05 | -0.03 |
| xfc_2000kW | DCFC | 3 | 2000 | 1363.636705 | 1466.6663 | 0.2 | -0.03 |
| xfc_3000kW | DCFC | 3 | 3000 | 1363.636364 | 2200 | 0.2 | -0.03 |

