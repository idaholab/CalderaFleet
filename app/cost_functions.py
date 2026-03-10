def flat_price_fun(strategy, df, config):
    price = config["Flat price"]["flat_price"]
    total_cost = (df[strategy].sum() / 60) * price
    return total_cost

def TOU_price_fun(strategy, df, config):     
    peak_wraps_midnight = config["TOU_window_inputs"]["wraps_midnight"]
    win_start = config["TOU_window_inputs"]["win_start"]
    win_end   = config["TOU_window_inputs"]["win_end"]

    if not peak_wraps_midnight:
        off_peak_start = win_end - 24
        off_peak_end = win_start
    else:
        off_peak_start = win_end
        off_peak_end   = win_start

    if not peak_wraps_midnight:
        p_start = off_peak_end
        p_end = off_peak_start
        mask1 = df["sim_time_hours"] >= p_start
        mask2 =  df["sim_time_hours"] < p_end
        peak_df = df[mask1 & mask2]
        off_peak_df = df[~(mask1 & mask2)]
    else:
        op_start = off_peak_start
        op_end = off_peak_end
        mask1 = df["sim_time_hours"] >= op_start
        mask2 =  df["sim_time_hours"] < op_end
        off_peak_df = df[ mask1 & mask2]
        peak_df = df[~(mask1 & mask2)]

    peak_cost = (peak_df[strategy].sum() / 60) * config["Time-of-use pricing"]["peak_price"]
    off_peak_cost = (off_peak_df[strategy].sum() / 60) * config["Time-of-use pricing"]["offpeak_price"]
    weighted_cost = (peak_cost * len(peak_df) + off_peak_cost * len(off_peak_df)) / (len(peak_df) + len(off_peak_df))

    return weighted_cost

def demand_charge_fun(strategy, df, config):
    energy_price = config["Demand charge pricing"]["energy_price"]
    capacity_price = config["Demand charge pricing"]["capacity_price"]

    total_energy_kwh = df[strategy].sum() / 60
    peak_demand_kw = df[strategy].max()

    energy_cost = total_energy_kwh * energy_price
    demand_cost = peak_demand_kw * capacity_price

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
