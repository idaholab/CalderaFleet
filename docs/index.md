<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# CalderaFleet User Guide

CalderaFleet helps organizations evaluate whether electric fleet plans can work in practice before committing to vehicles, chargers, routes, or operating assumptions. It connects route feasibility, charging infrastructure, station power demand, managed charging strategies, battery energy storage, and electricity cost analysis in one workflow-oriented tool.

The software is built around the practical questions that come up during fleet electrification planning:

- Can the fleet complete its planned itineraries without running out of charge?
- Where are charging delays, missed trips, or infeasible routes likely to appear?
- How does charger availability, charger power level, vehicle mix, battery size, or efficiency change the result?
- How many chargers are needed at each site, and which sites are under- or over-built?
- What power profile does fleet charging create for the grid?
- How much can managed charging or on-site battery energy storage reduce peaks and cost?
- How do different electricity tariffs affect operating cost?

This guide covers how to start CalderaFleet, prepare input files, run the available workflows, interpret outputs, and resolve common issues.

## Who Is It Intended For?

CalderaFleet is intended for analysts and planners who need to compare fleet electrification scenarios and support planning decisions with repeatable scenario analysis.

| User | Primary questions |
| --- | --- |
| Fleet Planner | Can the fleet operate as planned? Which itineraries, vehicles, or assumptions make electrification infeasible? |
| Infrastructure Planner | Where should chargers be placed, how many are needed, and what power levels are appropriate? |
| Utility or Grid Analyst | What load does fleet charging place on the grid, and how do managed charging or storage reduce peak demand? |
| Operations or Cost Analyst | What does charging cost under different tariffs, and where can operational or storage strategies reduce cost? |

## Workflows

CalderaFleet currently includes these user workflows:

| Workflow | Use it for |
| --- | --- |
| Fleet Route Viability Analysis | Check whether vehicles can complete planned routes and identify route, charging, or vehicle changes. |
| Power Demand Profile and Energy Cost Analysis | Estimate station power demand and compare electricity cost scenarios and charge control strategies. |
| OSRM Map Preparation | Prepare map data used by the route analysis workflow when map files are not already available. |
