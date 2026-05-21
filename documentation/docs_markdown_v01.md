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
##### Sheets:
- `Electric_Vehicle_Types`
- `Charger_Types`
- `Fleet_Vehicles`
- `Locations`
- `Trips`
- `Dwell_Charging`
- `Midroute_Charging`

### Input for Power Demand Profile and Energy Cost Anslysis
#### Excel spreadsheet with multiple sheets
##### Sheets:
- `Electric_Vehicle_Types`
- `Charger_Types`
- `Fleet_Vehicles`
- `Locations`
- `Trips`
- `Dwell_Charging`
- `Midroute_Charging`



### Definition of Each Sheet (some sheets are shared between the two input files)



#### Electric_Vehicle_Types
##### Columns:
- `vehicle_type`
- `battery_size_kWh`
- `efficiency_miles_per_kWh`

| Column name | Data type | Description |
|:------------|:---------:|:------------|
| `vehicle_type`               |  string   |  The identifier of the vehicle type                     |
| `battery_size_kWh`           |  float    |  The size (or capacity) of the vehicle's battery in kWh |
| `efficiency_miles_per_kWh`   |  float    |  The efficiency of the vehicle in miles-per-kWh.        |





#### Charger_Types
##### Columns:
- `charger_type`
- `charger_level`
- `charger_phase_connection`
- `AC/DC_power_limit_kW`
- `AC/DC_voltage_limits_V`
- `AC/DC_current_limit_A`
- `standby_real_power_kW`
- `standby_reactive_power_kVAR`

| Column name | Data type | Description |
|:------------|:---------:|:------------|
| `charger_type`                   |  string   |  The identifier of the charger type (or, EVSE type)   |
| `charger_level`                  |  string   |  This value is one of "L1", "L2", or "DCFC"           |
| `charger_phase_connection`       |  integer  |  Usually 1 for L1 and L2 chargers, and 3 for DCFC     |
| `AC/DC_power_limit_kW`           |  float    |  The identifier of the vehicle type                   |
| `AC/DC_voltage_limits_V`         |  float    |  The identifier of the vehicle type                   |
| `AC/DC_current_limit_A`          |  float    |  The identifier of the vehicle type                   |
| `standby_real_power_kW`          |  float    |  The identifier of the vehicle type                   |
| `standby_reactive_power_kVAR`    |  float    |  The identifier of the vehicle type                   |






#### Fleet_Vehicles
##### Columns:
- `vehicle_id`
- `vehicle_type`
- `start_SOC_percent`
- `target_end_SOC_percent`: (Optional) The minimum desired battery SOC at the end of the simulation. The simulation will seek to ensure, if possible, that the vehicle arrives at its final destination with greater than or equal to this battery SOC level.

| Column name | Data type | Description |
|:------------|:---------:|:------------|
| `vehicle_id` | datetype | descripton |
| `vehicle_type` | datetype | descripton |
| `start_SOC_percent` | datetype | descripton |
| `target_end_SOC_percent` | datetype | descripton |





#### Locations
##### Columns:
- `location_id`
- `latitude`
- `longitude`
- `short_description`
- `long_description`

| Column name | Data type | Description |
|:------------|:---------:|:------------|
| `location_id` | datetype | descripton |
| `latitude` | datetype | descripton |
| `longitude` | datetype | descripton |
| `short_description` | datetype | descripton |
| `long_description` | datetype | descripton |






#### Trips
##### Columns:
- `vehicle_id`
- `departure_location_id`
- `departure_time`
- `arrival_location_id`
- `arrival_time`

| Column name | Data type | Description |
|:------------|:---------:|:------------|
| `vehicle_id` | datetype | descripton |
| `departure_location_id` | datetype | descripton |
| `departure_time` | datetype | descripton |
| `arrival_location_id` | datetype | descripton |
| `arrival_time` | datetype | descripton |




#### Dwell_Charging
##### Columns:
- `location_id`
- `charger_type`
- `number_of_ports`

| Column name | Data type | Description |
|:------------|:---------:|:------------|
| `location_id` | datetype | descripton |
| `charger_type` | datetype | descripton |
| `number_of_ports` | datetype | descripton |





#### Midroute_Charging
##### Columns:
- `location_id`
- `charger_type`
- `number_of_ports`

| Column name | Data type | Description |
|:------------|:---------:|:------------|
| `location_id` | datetype | descripton |
| `charger_type` | datetype | descripton |
| `number_of_ports` | datetype | descripton |




#### Station_Configuration
##### Columns:
- `charger_id`
- `charger_type`
- `station_id`

| Column name | Data type | Description |
|:------------|:---------:|:------------|
| `charger_id` | datetype | descripton |
| `charger_type` | datetype | descripton |
| `station_id` | datetype | descripton |




#### Dwell_Events
##### Columns:
- `dwell_event_id`
- `charger_id`
- `vehicle_id`
- `vehicle_type`
- `dwell_start_time_hrs`
- `dwell_end_time_hrs`
- `arrival_soc_ratio`
- `departure_soc_ratio`

| Column name | Data type | Description |
|:------------|:---------:|:------------|
| `dwell_event_id` | datetype | descripton |
| `charger_id` | datetype | descripton |
| `vehicle_id` | datetype | descripton |
| `vehicle_type` | datetype | descripton |
| `dwell_start_time_hrs` | datetype | descripton |
| `dwell_end_time_hrs` | datetype | descripton |
| `arrival_soc_ratio` | datetype | descripton |
| `departure_soc_ratio` | datetype | descripton |


