# Power Demand Profile and Energy Cost Analysis

Use this workflow to estimate station power demand and compare electricity cost outcomes for different charging strategies.

## Inputs

The workflow accepts an Excel workbook with these sheets in this order:

| Sheet | Purpose |
| --- | --- |
| `Electric_Vehicle_Types` | Defines vehicle type battery capacity and efficiency. |
| `Charger_Types` | Defines charger power, voltage, current, and standby power values. |
| `Station_Configuration` | Maps chargers to stations. |
| `Dwell_Events` | Defines vehicle dwell windows, charger assignments, and state of charge targets. |

You can upload a workbook directly, or select an existing `.xlsx` file produced by the fleet route workflow.

## Basic Procedure

1. Open CalderaFleet and select **Power Demand Profile and Energy Cost Analysis**.
2. Choose an input source in the sidebar.
3. Upload or select the ICM input workbook.
4. Confirm that validation succeeds.
5. Select a station.
6. Choose a cost structure and charging strategy.
7. Run the simulation.
8. Review the station power profile and total electricity cost comparison.

## Cost Structures

The workflow supports these cost structures:

| Cost structure | Inputs |
| --- | --- |
| Flat price | Energy price. |
| Time-of-use pricing | Peak price, off-peak price, and peak window. |
| Demand charge | Energy price and capacity price. |

## Charging Strategies

Available strategies may include immediate charging, time-of-use-aware charging, random charging strategies, and battery energy storage peak shaving depending on the selected configuration.
