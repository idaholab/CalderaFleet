# Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

from pathlib import Path
import sys
import os
import pandas as pd
from collections import defaultdict
from typing import List
import time
import numpy as np
import streamlit as st
from datetime import datetime, timedelta


SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "libs"))

from Caldera_ICM import interface_to_SE_groups
from Caldera_models import (
    EVSE_characteristics,
    EVSE_level,
    EVSE_phase,
    EV_characteristics,
    battery_chemistry,
)
from Caldera_globals import *

from app.ui_helpers import (
    first_monday_morning_before
)


def station_id_to_grid_node_id(station_id) -> str:
    return f"station_{int(station_id)}"

def get_L2_control_strategy_parameters(strategy, config) -> L2_control_strategy_parameters:
    
    random_seed = 100
    if strategy == "Time of Use Immediate" or strategy == "Time of Use Random":
        
        if strategy == "Time of Use Immediate":
            randomization_method_residential = "M1"
        elif strategy == "Time of Use Random":
            randomization_method_residential = "M2"
        
        # Both TOU-I and and TOU-R use same ES100-A 
        random_seed = config["random_seed"]

        if "TOU_window_inputs" in config:
            peak_wraps_midnight = config["TOU_window_inputs"]["peak_wraps_midnight"]
            win_start = config["TOU_window_inputs"]["win_start"]
            win_end   = config["TOU_window_inputs"]["win_end"]
        else:
            peak_wraps_midnight = False    # peak period crosses midnight
            win_start = 16
            win_end   = 23

        if not peak_wraps_midnight:
            # Peak is [win_start, win_end) → Off-peak wraps midnight: [win_end-24, 0) ∪ [0, win_start)
            TOU_start_residential = win_end-24
            TOU_end_residential   = win_start
        else:
            # Peak wraps midnight: [win_end-24, 0) ∪ [0, win_start) → Off-peak is the non-wrapping middle: [win_start, win_end)
            TOU_start_residential = win_start
            TOU_end_residential   = win_end

    else:
        if strategy == "Random Start":
            random_seed = config["random_seed"]
        randomization_method_residential = "M1"
        TOU_start_residential = 1 
        TOU_end_residential = 7

    TOU_start_public = 10
    TOU_end_public = 16

    randomization_method_public = "M2"
    M1_delay_period_hrs = 0.25
    
    
    ES100_A = ES100_L2_parameters() 
    ES100_A.beginning_of_TofU_rate_period__time_from_midnight_hrs = TOU_start_residential
    ES100_A.end_of_TofU_rate_period__time_from_midnight_hrs = TOU_end_residential
    ES100_A.randomization_method = randomization_method_residential
    ES100_A.M1_delay_period_hrs = M1_delay_period_hrs
    ES100_A.random_seed = random_seed

    ES100_B = ES100_L2_parameters()
    ES100_B.beginning_of_TofU_rate_period__time_from_midnight_hrs = TOU_start_public
    ES100_B.end_of_TofU_rate_period__time_from_midnight_hrs = TOU_end_public
    ES100_B.randomization_method = randomization_method_public
    ES100_B.M1_delay_period_hrs = M1_delay_period_hrs
    ES100_B.random_seed = random_seed
    
    ES110 = ES110_L2_parameters()
    ES110.random_seed = random_seed

    ES200 = ES200_L2_parameters()
    ES200.weight_factor_to_calculate_valley_fill_target = 0.0

    ES300 = ES300_L2_parameters()
    ES300.weight_factor_to_calculate_valley_fill_target = 0.0

    #ES400 = ES400_L2_parameters()
    #ES400.communication = false

    random_err = normal_random_error()
    random_err.seed = random_seed
    random_err.stdev = 200
    random_err.stdev_bounds = 1.5

    ES500 = ES500_L2_parameters()
    ES500.aggregator_timestep_mins = 15
    ES500.off_to_on_lead_time_sec = random_err
    ES500.default_lead_time_sec = random_err
    
    LPF = LPF_parameters_randomize_window_size()
    LPF.is_active = True
    LPF.seed = random_seed 
    LPF.window_size_LB = 2 
    LPF.window_size_UB = 18
    LPF.window_type = LPF_window_enum.Rectangular

    VS100 = VS100_L2_parameters()
    VS100.target_P3_reference__percent_of_maxP3 = 90
    VS100.max_delta_kW_per_min = 1000
    VS100.volt_delta_kW_curve_puV = [0.95, 0.99, 1.0, 1.03, 1.05]
    VS100.volt_delta_kW_percP = [-40, -2, 0, 0, 10]
    VS100.voltage_LPF = LPF

    VS200_A = VS200_L2_parameters()
    VS200_A.target_P3_reference__percent_of_maxP3 = 70
    VS200_A.max_delta_kVAR_per_min = 1000
    VS200_A.volt_var_curve_puV = [0.95, 0.975, 0.99, 1, 1.03, 1.05]
    VS200_A.volt_var_curve_percQ = [-100, -25, -5, 0, 0, 20]
    VS200_A.voltage_LPF = LPF

    VS200_B = VS200_L2_parameters()
    VS200_B.target_P3_reference__percent_of_maxP3 = 70
    VS200_B.max_delta_kVAR_per_min = 1000
    VS200_B.volt_var_curve_puV = [0.95, 0.975, 0.99, 1, 1.03, 1.05]
    VS200_B.volt_var_curve_percQ = [-100, -25, -5, 0, 0, 20]
    VS200_B.voltage_LPF = LPF

    VS200_C = VS200_L2_parameters()
    VS200_C.target_P3_reference__percent_of_maxP3 = 70
    VS200_C.max_delta_kVAR_per_min = 1000
    VS200_C.volt_var_curve_puV = [0.95, 0.975, 0.99, 1, 1.03, 1.05]
    VS200_C.volt_var_curve_percQ = [-100, -25, -5, 0, 0, 20]
    VS200_C.voltage_LPF = LPF

    VS300 = VS300_L2_parameters()
    VS300.target_P3_reference__percent_of_maxP3 = 90
    VS300.max_QkVAR_as_percent_of_SkVA = 90
    VS300.gamma = 1.0
    VS300.voltage_LPF = LPF

    params = L2_control_strategy_parameters()
    params.ES100_A = ES100_A
    params.ES100_B = ES100_B
    params.ES110 = ES110
    params.ES200 = ES200
    params.ES300 = ES300
    #params.ES400 = ES400
    params.ES500 = ES500
    params.VS100 = VS100
    params.VS200_A = VS200_A
    params.VS200_B = VS200_B
    params.VS200_C = VS200_C
    params.VS300 = VS300

    return params

def df_to_charge_events(dwell_events_df: pd.DataFrame, strategy) -> List[charge_event_data]:

    control_enums = control_strategy_enums()

    if strategy == "Uncontrolled":
        control_enums.inverter_model_supports_Qsetpoint = False
        control_enums.ES_control_strategy = L2_control_strategies_enum.NA
        control_enums.VS_control_strategy = L2_control_strategies_enum.NA
        control_enums.ext_control_strategy = "NA"

    elif strategy == "Time of Use Immediate":
        control_enums.inverter_model_supports_Qsetpoint = False
        control_enums.ES_control_strategy = L2_control_strategies_enum.ES100_A
        control_enums.VS_control_strategy = L2_control_strategies_enum.NA
        control_enums.ext_control_strategy = "NA"

    elif strategy == "Time of Use Random":
        control_enums.inverter_model_supports_Qsetpoint = False
        control_enums.ES_control_strategy = L2_control_strategies_enum.ES100_A
        control_enums.VS_control_strategy = L2_control_strategies_enum.NA
        control_enums.ext_control_strategy = "NA"
    
    elif strategy == "Random Start":
        control_enums.inverter_model_supports_Qsetpoint = False
        control_enums.ES_control_strategy = L2_control_strategies_enum.ES110
        control_enums.VS_control_strategy = L2_control_strategies_enum.NA
        control_enums.ext_control_strategy = "NA"

    scc = stop_charging_criteria()

    # Find the first monday morning before the earliest time in the data, to be our
    # simulation reference point.
    earliest_datetime = datetime(9999, 1, 1)
    for i in range(0,len(dwell_events_df)):
        row = dwell_events_df.iloc[[i]]
        dwell_start_time = pd.to_datetime(row["dwell_start_time"].item())
        dwell_end_time = pd.to_datetime(row["dwell_end_time"].item()) 
        if( dwell_start_time < dwell_end_time ):
            earliest_datetime = dwell_start_time
        if( dwell_end_time < dwell_start_time ):
            earliest_datetime = dwell_end_time
    first_monday_morning_before_earliest_datetime = first_monday_morning_before( earliest_datetime )

    return [
        charge_event_data(
            r.dwell_event_id,
            1, # SE_group_id
            r.charger_id,
            r.vehicle_id,
            r.vehicle_type,
            int((r.dwell_start_time - first_monday_morning_before_earliest_datetime).total_seconds()),
            int((r.dwell_end_time - first_monday_morning_before_earliest_datetime).total_seconds()),
            r.arrival_SOC_percent,
            r.departure_SOC_percent,
            scc,
            control_enums
        )
        for r in dwell_events_df.itertuples(index=False)
    ]

def df_to_SE_groups(df: pd.DataFrame) -> List[SE_group_configuration]:

    groups = defaultdict(list)
    for r in df.itertuples(index=False):
        se = SE_configuration(
            r.station_id,
            int(r.charger_id),
            str(r.charger_type),
            0.0,
            0.0,
            station_id_to_grid_node_id(r.station_id),
            "U",
        )
        groups[se.SE_group_id].append(se)

    return [SE_group_configuration(gid, ses) for gid, ses in groups.items()]


def df_to_EV_inventory(icm_ev_inputs_df: pd.DataFrame):

    chemistry_map = {
        "LTO": battery_chemistry.LTO,
        "LMO": battery_chemistry.LMO,
        "NMC": battery_chemistry.NMC,
    }

    return {
        str(r.EV_type): EV_characteristics(
            str(r.EV_type),
            chemistry_map[str(r.battery_chemistry)],
            float(r.usable_battery_size_kWh),
            float(r.range_miles),
            float(r["efficiency_Wh/Mile"]),
            float(r.AC_charge_rate_kW),
            bool(r.DCFC_capable),
            float(r.max_c_rate),
            float(r.pack_voltage_at_peak_power_V),
        )
        for _, r in icm_ev_inputs_df.iterrows()
    }


def df_to_EVSE_inventory(charger_types_df: pd.DataFrame):

    level_map = {
        "L1": EVSE_level.L1,
        "L2": EVSE_level.L2,
        "DCFC": EVSE_level.DCFC,
    }
    phase_map = {
        "1": EVSE_phase.singlephase,
        "one": EVSE_phase.singlephase,
        "3": EVSE_phase.threephase,
        "three": EVSE_phase.threephase,
    }

    return {
        str(r.EVSE_type): EVSE_characteristics(
            str(r.EVSE_type),
            level_map[str(r.EVSE_level)],
            phase_map[str(r.EVSE_phase_connection).lower()],
            float(r["AC/DC_power_limit_kW"]),
            float(r["AC/DC_voltage_limits_V"]),
            float(r["AC/DC_current_limit_A"]),
            float(r.standby_real_power_kW),
            float(r.standby_reactive_power_kVAR),
        )
        for _, r in charger_types_df.iterrows()
    }

@st.cache_data
def run_icm_sim(dwell_events_df,
                station_configuration_df,
                icm_ev_inputs_df,
                charger_types_df,
                strategy,
                config,
                icm_inputs_dir=Path(str(SCRIPT_DIR)),
                simulation_length_days=1 ):

    charge_events = df_to_charge_events(dwell_events_df, strategy)
    se_groups = df_to_SE_groups(station_configuration_df)
    ev_inventory = df_to_EV_inventory(icm_ev_inputs_df)
    evse_inventory = df_to_EVSE_inventory(charger_types_df)

    if False:

        for ce in charge_events:
            print(
                f"CE("
                f"id={ce.charge_event_id}, "
                f"SE_group={ce.SE_group_id}, "
                f"SE={ce.SE_id}, "
                f"PEV={ce.vehicle_id}, "
                f"type={ce.vehicle_type}, "
                f"arr={ce.arrival_unix_time}, "
                f"dep={ce.departure_unix_time}, "
                f"SOC_i={ce.arrival_SOC}, "
                f"SOC_f={ce.departure_SOC}"
        #        f"scc={ce.stop_charge}, "
        #        f"ctrl={ce.control_enums}"
                f")"
            )

        for g in se_groups:
            for se in g.SEs:
                print(
                    f"SE_Group("
                    f"group_g_id={g.SE_group_id}, "
                    f"SE_g_id={se.SE_group_id}, "
                    f"SE_id={se.SE_id}, "
                    f"SE_type={se.supply_equipment_type}, "
                    f"lat={se.lattitude}, "
                    f"lon={se.longitude}, "
                    f"node_id={se.grid_node_id}, "
                    f"loc_type={se.location_type}"
                    f")"
                )

    create_charge_profile_library = True
    ramping_by_pevType_seType = []
    EV_ramping_map = {}
    
    CE_queuing_inputs = charge_event_queuing_inputs()
    CE_queuing_inputs.max_allowed_overlap_time_sec = 0.0
    CE_queuing_inputs.queuing_mode = queuing_mode_enum.overlapLimited_mostRecentlyQueuedHasPriority
    
    data_start_unix_time = 0
    data_timestep_sec = 60
    steps =  int(int( (7*24*3600) - (data_start_unix_time) )/ int(data_timestep_sec))
    actual_load_akW = [0.0] * steps
    forecast_load_akW = [0.0] * steps
    
    adjustment_interval_hrs = 0.0
    L2_parameters = get_L2_control_strategy_parameters(strategy, config)
    ensure_pev_charge_needs_met = True

    start_unix_time_sec = 0.0
    end_unix_time_sec = simulation_length_days*24*3600
    timestep_sec = 60

    station_ids = sorted(station_configuration_df["station_id"].astype(int).unique().tolist())
    grid_node_ids = [station_id_to_grid_node_id(station_id) for station_id in station_ids]

    pu_Vrms = {grid_node_id: 1.0 for grid_node_id in grid_node_ids}
    
    PQ_vals = {}

    icm_inputs = interface_to_SE_groups_inputs(
        create_charge_profile_library,
        {},
        [],
        CE_queuing_inputs,
        se_groups,
        data_start_unix_time,
        data_timestep_sec,
        actual_load_akW,
        forecast_load_akW,
        adjustment_interval_hrs,
        L2_parameters,
        ensure_pev_charge_needs_met
    )

    icm = interface_to_SE_groups(ev_inventory, evse_inventory, icm_inputs)
    print("ICM initialized", flush=True)
    
    icm.add_charge_events(charge_events)
    
    prev_unix_time_sec = start_unix_time_sec
    now_unix_time_sec = start_unix_time_sec + timestep_sec
    
    start_time = time.time()

    i = 0
    sim_time_hours = []
    power_profile_kW = {grid_node_id: [] for grid_node_id in grid_node_ids}
    while (now_unix_time_sec < end_unix_time_sec):
        PQ_vals = icm.get_charging_power(prev_unix_time_sec, now_unix_time_sec, pu_Vrms)
        for grid_node_id in grid_node_ids:
            power_profile_kW[grid_node_id].append(PQ_vals[grid_node_id][0])
        sim_time_hours.append((now_unix_time_sec - timestep_sec) / 3600.0)
        if( i % 200 == 0 ):
            print("ICM progress:  now_unix_time_sec: "+str(now_unix_time_sec)+"  end_unix_time_sec: "+str(end_unix_time_sec)+"  loop: "+str(i), flush=True )
        prev_unix_time_sec = now_unix_time_sec
        now_unix_time_sec += timestep_sec
        i += 1
    print("ICM completed", flush=True)
    
    return_df_data = dict()
    return_df_column_order = []
    return_df_data["sim_time_hours"] = sim_time_hours
    return_df_column_order.append("sim_time_hours")
    for grid_node_id, data in power_profile_kW.items():
        return_df_data[grid_node_id] = list(data)
        return_df_column_order.append(grid_node_id)
    return_df = pd.DataFrame(return_df_data)
    return_df = return_df.reindex(columns=return_df_column_order)
    
    return return_df
