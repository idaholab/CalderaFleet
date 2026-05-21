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

OpenStreetMap regional files can be large. Download and process the smallest region that contains the routes you need to analyze. For repeat runs, reuse an already prepared map instead of downloading and processing the same region again.
