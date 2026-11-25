<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# OSRM Map Preparation

Use this workflow when route analysis map files are not already available.

## What the Workflow Does

The map preparation workflow helps users:

1. Download a regional OpenStreetMap `.osm.pbf` file.
2. Select or define a region box.
3. Run OSRM preparation commands.
4. Save the generated map artifacts for use by route analysis.

## Map Storage

The application looks for map data in its configured maps directory. In a Docker deployment, this should usually be a mounted volume so map downloads and prepared files persist outside the container.

## Practical Guidance

OpenStreetMap regional files can be large.
Download and process the smallest region that contains the routes you need to analyze.
The process has two steps:
(1) Downloading a map that covers a large region including your region of interest, and
(2) selecting a box within that area that can be processed and prepared for routing.
Always make sure the selected box lies fully within the downloaded map area.
For repeat runs, reuse an already prepared map instead of downloading and processing the same region again.

### Option to increase docker container memory

If it is necessary to download and process a very large map, it may require more RAM than your docker container was granted permission to use. If this is the case, try running the docker container with these extra flags:
```bash
--memory=16g --memory-swap=16g
```
Make sure to put the same value for both the memory and memory-swap flags.
We suggest that you specify a value a little bit smaller than the total amount of RAM on your system.
For example, if you have a system with 32 GB of RAM, then perhaps `24g` would be a good choice.
Or, if you have a system with 16 GB of RAM, then perhaps `14g` would be a good choice.
