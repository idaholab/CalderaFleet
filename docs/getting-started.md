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
    - `docker run -p 8501:8501 containers.github.inl.gov/caldera/calderafleet:latest`
    - Open CalderaFleet in a browser: `http://localhost:8501`
- If the image pull fails, confirm that you are on the required network and authenticated to the internal container registry.

### macOS
- Go to https://www.docker.com/ to download and install Docker
- Open Docker Desktop for the first time to ensure it works, and keep Docker Desktop open to ensure the docker daemon is running.
- Open a Terminal window. The Terminal application is usually located in /Applications/Utilities.
- Run the following command in the Terminal window:
    - `docker pull containers.github.inl.gov/caldera/calderafleet:latest`
    - `docker run -p 8501:8501 containers.github.inl.gov/caldera/calderafleet:latest`
    - Open CalderaFleet in a browser: `http://localhost:8501`
- If the image pull fails, confirm that you are on the required network and authenticated to the internal container registry.


## Installation from Source

Use this path when you need to build the image yourself from the CalderaFleet repository.

```bash
git clone https://github.inl.gov/Caldera/CalderaFleet.git
cd CalderaFleet
docker build -t calderafleet-image -f docker/Dockerfile .
docker run -p 8501:8501 calderafleet-image
```

Open CalderaFleet in a browser:

```text
http://localhost:8501
```


## First Launch

CalderaFleet opens on a workflow selection page. Choose the route analysis workflow to evaluate planned fleet trips, or choose the energy cost workflow to analyze station demand and electricity cost.

## Map Data

The route analysis workflow expects map data to be available to the running container. In Docker deployments, mount or copy map files into the location configured for the container. A mounted volume is preferred when map data should persist across container runs.

Use the OSRM map preparation workflow when you need to download an OpenStreetMap `.osm.pbf` file and prepare regional map data for routing.

## Legacy Docker Build

The previous Docker build has been retained as `docker/Dockerfile_legacy` for historical troubleshooting. New installations should use `docker/Dockerfile`.
