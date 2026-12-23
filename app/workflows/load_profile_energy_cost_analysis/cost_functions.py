# Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED



def flat_price_fun(strategy, df, config):
    price = config["Flat price"]["flat_price"]
    total_cost = (df[strategy].sum() / 60) * price
    return total_cost



def TOU_price_fun(strategy, df, config): 
    peak_wraps_midnight = config["TOU_window_inputs"]["peak_wraps_midnight"]
    win_start = config["TOU_window_inputs"]["win_start"]
    win_end   = config["TOU_window_inputs"]["win_end"]
    
    timestep_hrs = df["sim_time_hours"][1] - df["sim_time_hours"][0]
    
    # Local helper only. Do not add this to df, because df is also displayed to the user.
    hour_of_day = df["sim_time_hours"] % 24.0
    mask1 = hour_of_day < win_start
    mask2 = hour_of_day >= win_end
    
    if not peak_wraps_midnight:
        off_peak_df = df[mask1 | mask2]
        peak_df = df[~(mask1 | mask2)]
    else:
        peak_df = df[mask1 | mask2]
        off_peak_df = df[~(mask1 | mask2)]

    peak_cost = (peak_df[strategy].sum() * timestep_hrs) * config["Time-of-use pricing"]["peak_price"]
    off_peak_cost = (off_peak_df[strategy].sum() * timestep_hrs) * config["Time-of-use pricing"]["offpeak_price"]
    
    wt1 = len(peak_df) / (len(peak_df) + len(off_peak_df))
    wt2 = len(off_peak_df) / (len(peak_df) + len(off_peak_df))
    weighted_cost = (peak_cost * wt1 + off_peak_cost * wt2)
    
    return weighted_cost



def simulated_days(df):
    """Length of the simulated period in days, from the time column of the results."""
    timestep_hrs = df["sim_time_hours"][1] - df["sim_time_hours"][0]
    return len(df) * timestep_hrs / 24.0


def demand_charge_proration_factor(df, config):
    """Fraction of one billing period covered by the simulation.

    The capacity price is a charge per billing period (usually a month), but the
    simulation covers only a few days. Scaling by this factor makes the demand charge
    cost cover the same period as the energy cost.
    """
    billing_period_days = config["Demand charge pricing"]["billing_period_days"]
    return simulated_days(df) / billing_period_days


def demand_charge_fun(strategy, df, config):
    energy_price = config["Demand charge pricing"]["energy_price"]
    capacity_price = config["Demand charge pricing"]["capacity_price"]

    total_energy_kwh = df[strategy].sum() / 60
    peak_demand_kw = df[strategy].max()

    energy_cost = total_energy_kwh * energy_price
    demand_cost = peak_demand_kw * capacity_price * demand_charge_proration_factor(df, config)

    return energy_cost + demand_cost


def calculate_electricity_price(df, scenarios, config):

    flat_price_str = "Flat price"
    TOU_price_str = "Time-of-use pricing"
    demand_charge_price_str = "Demand charge pricing"

    price_result = {}

    if flat_price_str in config:
        price_result = {
            scenario: flat_price_fun(scenario, df, config)
            for scenario in scenarios
        }

    elif TOU_price_str in config:
        price_result = {
            scenario: TOU_price_fun(scenario, df, config)
            for scenario in scenarios
        }

    elif demand_charge_price_str in config:
        price_result = {
            scenario: demand_charge_fun(scenario, df, config)
            for scenario in scenarios
        }

    print(price_result)
    return price_result
