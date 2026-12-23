<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# Getting Started

CalderaFleet is distributed as a ready-to-run Docker image:

```text
ghcr.io/idaholab/calderafleet:latest
```

You do not need to build anything or sign in to download it. Install Docker, create a folder for map data, and run one command.

## System Requirements

- Microsoft Windows, macOS, or Linux
- [Docker Desktop](https://docs.docker.com/get-started/introduction/get-docker-desktop/) (on Windows, Docker Desktop requires WSL 2)
- More than 20 GB of free disk space
- At least 8 GB of RAM (16 GB or 32 GB or more is better)
- A multi-core CPU (4 or 8 or more cores is better)

Higher-end computers are recommended.
The image itself is about 2 GB, and downloaded maps can add over 15 GB of map data, depending on the region.
Simulations use all available CPU cores, so more cores means shorter run times.
Map processing can use over 4 GB of RAM for large regions.
On lower-end machines the software will likely run too slowly for productive work.

## Install and Run

### 1. Install Docker

Download and install [Docker Desktop](https://docs.docker.com/get-started/introduction/get-docker-desktop/), then open it.
Keep Docker Desktop running whenever you use CalderaFleet.

Confirm Docker works by opening a terminal (PowerShell on Windows, Terminal on macOS) and running:

```bash
docker --version
```

### 2. Create a maps folder

Create an empty folder that CalderaFleet will use to store map data, for example:

- Windows: `C:\Users\USER_NAME\Documents\calderafleet-maps`
- macOS: `/Users/USER_NAME/Documents/calderafleet-maps`
- Linux: `/home/USER_NAME/calderafleet-maps`

Replace `USER_NAME` with your user name.
Maps you download inside CalderaFleet are saved in this folder, so they are kept between runs and only need to be downloaded once.

### 3. Download the image

In the same terminal window you used in step 1 (PowerShell on Windows, Terminal on macOS or Linux), run:

```bash
docker pull ghcr.io/idaholab/calderafleet:latest
```

### 4. Start CalderaFleet

In the same terminal window, run the command for your operating system, replacing the maps folder path with the folder you created in step 2.
Keep the window open while you use CalderaFleet.

**Windows (PowerShell):**

```powershell
docker run --rm --name calderafleet -p 8501:8501 --mount "type=bind,source=C:\Users\USER_NAME\Documents\calderafleet-maps,target=/app/CalderaFleet/mounted_maps_data_directory" ghcr.io/idaholab/calderafleet:latest
```

**macOS and Linux (Terminal):**

```bash
docker run --rm --name calderafleet -p 8501:8501 --mount "type=bind,source=$HOME/Documents/calderafleet-maps,target=/app/CalderaFleet/mounted_maps_data_directory" ghcr.io/idaholab/calderafleet:latest
```

!!! note "Apple silicon Macs (M1 and later)"
    The image is built for Intel/AMD (`linux/amd64`) processors. On Apple silicon, add `--platform linux/amd64` after `docker run`. Docker Desktop runs the image through emulation, which works but is slower than on an Intel/AMD computer.

What the options mean:

| Option | Purpose |
| --- | --- |
| `--rm` | Removes the container when it stops. Your maps are kept because they are stored in your maps folder. |
| `--name calderafleet` | Names the container so it is easy to stop. |
| `-p 8501:8501` | Makes the app available at `http://localhost:8501`. |
| `--mount ...` | Connects your maps folder to the container. The `target` must be exactly `/app/CalderaFleet/mounted_maps_data_directory`. |

### 5. Open CalderaFleet

Open [http://localhost:8501](http://localhost:8501) in a web browser.

### Stop CalderaFleet

Press `Ctrl+C` in the terminal where CalderaFleet is running, or run this from another terminal:

```bash
docker stop calderafleet
```

## Updating CalderaFleet

To get the newest release, pull the image again, then start CalderaFleet with the same `docker run` command:

```bash
docker pull ghcr.io/idaholab/calderafleet:latest
```

Your maps folder is not affected by updates.

### Running a specific version

`latest` always points to the newest release.
To use a specific version, replace `latest` with the version number in both the `docker pull` and `docker run` commands, for example:

```bash
docker pull ghcr.io/idaholab/calderafleet:1.0.0-alpha
```

Available versions are listed on the [package page](https://github.com/idaholab/CalderaFleet/pkgs/container/calderafleet) and the [releases page](https://github.com/idaholab/CalderaFleet/releases).

## First Launch

CalderaFleet opens on a workflow selection page. Choose the route analysis workflow to evaluate planned fleet trips, or choose the energy cost workflow to analyze station demand and electricity cost.

## Map Data

The route analysis workflow needs prepared map data for the region your routes are in.
Use the [OSRM map preparation workflow](workflows/osrm-map-preparation.md) to download an OpenStreetMap `.osm.pbf` file and prepare a region for routing.
Prepared maps are saved in your maps folder and can be reused in later runs.

If you start CalderaFleet without the `--mount` option, the app shows a message that the maps directory was not found, and maps you prepare are lost when the container stops.

## Input Data Formats

The user is expected to prepare Excel files that conform to the expected input file formats as described in this documentation. These files will contain all the data that describes your particular set of fleet vehicles, and the routes and charge events that are of interest to you.  This data allows CalderaFleet to set up and run each simulation.  Take careful note of the formats of each type of input file as described in this documentation.

## Building from Source

Most users should use the published image above.
Building the image from source currently requires INL-internal resources: the CalderaBESS dependency, which is not publicly available, and the INL network, which the build uses to install INL's certificate.
A public clone of this repository therefore cannot be built on its own.
Developers with access can build with:

```bash
git clone https://github.com/idaholab/CalderaFleet.git
cd CalderaFleet
git submodule update --init --recursive
docker build -t calderafleet-image -f docker/Dockerfile .
```

Then run it with the `docker run` command above, replacing `ghcr.io/idaholab/calderafleet:latest` with `calderafleet-image`.
