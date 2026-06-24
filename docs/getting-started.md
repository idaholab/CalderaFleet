# Getting Started

## Prerequisites

CalderaFleet is distributed and run with Docker. Install Docker before using either installation path below.

Use the official Docker instructions for your operating system:

[Install Docker Desktop](https://docs.docker.com/get-started/introduction/get-docker-desktop/)

After installation, confirm Docker is available:

```bash
docker --version
```

The source installation path also requires Git:

```bash
git --version
```

!!! note
    The repository and container registry URLs shown below are currently internal. They are included here as placeholders and can be updated when public distribution locations are available.

## System Requirements

- Microsoft Windows, macOS, or Linux
- More than 20 GB of free hard drive space
- Minimum 8 GB of RAM. (Ideally 16 GB or 32 GB or more.)
- Powerful CPU. (Ideally with 4 or 8 or more cores)
- Docker Desktop
- In Microsoft Windows, WSL is required for Docker Desktop to work.

Ideally only higher-end computers should be used to run CalderaFleet.
A system with a powerful CPU that has many cores, a large amount of RAM, and plenty of available hard drive space is preferable.
This will allow plenty of room for downloaded maps (which can result in over 15 GB of extra map data that is used by the routing system, depending on the map size),
as well as allow the simulations to utilize all the system's CPU cores to minimize simulation time.
The map-processing step sometimes requires a large amount of available RAM in order to complete
(sometimes over 4 GB of RAM is used while processing downloaded map data, if the map is large). 
For lower-end machines the software will likely run much slower than is feasible for productive work.

## Install Instructions

Install instructions for Windows and Mac are described as follows.

### Microsoft Windows
- Go to https://www.docker.com/ to download and install Docker
- Open Docker Desktop for the first time, ensure WSL is installed, and keep Docker Desktop open to ensure the docker daemon is running.
- Create a directory on your computer that you will use to download and store OSRM maps data for CalderaFleet to use.
    - For example, you could create an empty directory located at `C:\Users\USER_NAME\Documents\mycalderafleetmaps`, replacing `USER_NAME` with your actual user name.
- Open Windows Powershell
- Run the following commands (one at a time) in the Powershell window, but ensure that your chosen path to your maps directory is included in the command in place of the `C:\Path\to\shared\maps\directory` placeholder:

```bash
docker pull containers.github.inl.gov/caldera/calderafleet:latest
docker run -p 8501:8501 --mount type=bind,source=C:\Path\to\shared\maps\directory,target=/app/CalderaFleet/mounted_maps_data_directory containers.github.inl.gov/caldera/calderafleet:latest
```
- Note: The target path for the mounted maps directory must be `/app/CalderaFleet/mounted_maps_data_directory`, as shown in the command above.
- Open CalderaFleet in a browser: `http://localhost:8501`
- If the image pull fails, confirm that you are on the required network and authenticated to the internal container registry.

### macOS
- Go to https://www.docker.com/ to download and install Docker
- Open Docker Desktop for the first time to ensure it works, and keep Docker Desktop open to ensure the docker daemon is running.
- Create a directory on your computer that you will use to download and store OSRM maps data for CalderaFleet to use.
    - For example, you could create an empty directory located at `/Users/USER_NAME/Documents/mycalderafleetmaps`, replacing `USER_NAME` with your actual user name.
- Open a Terminal window. The Terminal application is usually located in /Applications/Utilities.
- Run the following commands (one at a time) in the Terminal window, but ensure that your chosen path to your maps directory is included in the command in place of the `/Path/to/shared/maps/directory` placeholder:

```bash
docker pull containers.github.inl.gov/caldera/calderafleet:latest
docker run -p 8501:8501 --mount type=bind,source=/Path/to/shared/maps/directory,target=/app/CalderaFleet/mounted_maps_data_directory containers.github.inl.gov/caldera/calderafleet:latest
```
- Note: The target path for the mounted maps directory must be `/app/CalderaFleet/mounted_maps_data_directory`, as shown in the command above.
- Open CalderaFleet in a browser: `http://localhost:8501`
- If the image pull fails, confirm that you are on the required network and authenticated to the internal container registry.


## Installation from Source

Use this path when you need to build the image yourself from the CalderaFleet repository.

```bash
git clone https://github.inl.gov/Caldera/CalderaFleet.git
cd CalderaFleet
docker build -t calderafleet-image -f docker/Dockerfile .
docker run -p 8501:8501 --mount type=bind,source=/Path/to/shared/maps/directory,target=/app/CalderaFleet/mounted_maps_data_directory calderafleet-image
```

Open CalderaFleet in a browser:

```text
http://localhost:8501
```


## First Launch

CalderaFleet opens on a workflow selection page. Choose the route analysis workflow to evaluate planned fleet trips, or choose the energy cost workflow to analyze station demand and electricity cost.

## Map Data

The route analysis workflow expects map data to be available to the running container. When running `docker run ...` make sure the `--mount` flag is used to mount a shared directory within the container. This allows the directory to be visible to both your file system and to the container's file system. This will allow maps data to be downloaded only once and have that data persist across container runs.

Use the OSRM map preparation workflow for more information on how to download an OpenStreetMap `.osm.pbf` file and prepare regional map data for routing.


## Input Data Formats

The user is expected to prepare Excel files that conform to the expected input file formats as described in this documentation. These files will contain all the data that describes your particular set of fleet vehicles, and the routes and charge events that are of interest to you.  This data allows CalderaFleet to set up and run each simulation.  Take careful note of the formats of each type of input file as described in this documentation.


## Legacy Docker Build

The previous Docker build has been retained as `docker/Dockerfile_legacy` for historical troubleshooting. New installations should use `docker/Dockerfile`.
