<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# Power Demand Profile and Energy Cost Analysis

Use this workflow to estimate station power demand and compare electricity cost outcomes for different charging strategies.

## Inputs

The workflow accepts an Excel workbook with with these required and optional sheets.

Required sheets:

| Sheet | Purpose |
| --- | --- |
| `Electric_Vehicle_Types` | Defines vehicle type battery capacity and efficiency. |
| `Station_Configuration` | Maps chargers to stations. |
| `Dwell_Events` | Defines vehicle dwell windows, charger assignments, and state of charge targets. |

Optional sheets:

| Sheet | Purpose |
| --- | --- |
| `Charger_Types` | Defines charger power, voltage, current, and standby power values. If not included, then default charger types will be used. |
| `Locations` | If included, provides location details of locations where stations are located to help differentiate stations in the user interface. |
| `Station_Locations` | If included, specifies each station's location and station-type to to help differentiate stations in the user interface. |

You can upload a workbook directly, or select an existing `.xlsx` file produced by the fleet route workflow.

Please see the Input Files section for more details on the specific format of these sheets and the required data columns.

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
| Demand charge | Energy price, capacity price, and billing period length. |

### Demand charge proration

A demand charge is billed once per billing period (usually a month) on the highest power demand in that period, but the simulation usually covers only a few days.
To keep the result comparable with the energy cost, which covers only the simulated days, the demand charge is prorated to the simulated length:

```text
demand charge cost = peak demand (kW) × capacity price ($/kW) × simulated days / billing period days
total cost         = energy (kWh) × energy price ($/kWh) + demand charge cost
```

For example, with a 2-day simulation, a 30-day billing period, a peak of 100 kW, and a capacity price of $10/kW, the demand charge cost is 100 × 10 × 2/30 = $66.67 instead of $1,000.

The billing period defaults to 30 days and can be changed in the demand charge inputs.
Proration assumes the simulated days are typical of the billing period, so the simulated peak is used as the peak for the whole period.

## Charging Strategies

Available strategies may include immediate charging, time-of-use-aware charging, random charging strategies, and battery energy storage peak shaving depending on the selected configuration.
