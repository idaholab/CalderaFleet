# Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

import os
import sys
from pathlib import Path

file_dir = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = Path(__file__).resolve().parents[3]
# This should never be inserted at index = 0 because
# the path at index = 0 should not be changed becuase
# some libraries require this.
# We are inserting at index 1.
index = 1
sys.path.insert(index, str(PROJECT_ROOT / "libs"))
sys.path.insert(index, str(PROJECT_ROOT / "libs" / "BESS" / "Helpers"))

#======================================

from time import time
from py_EC_Battery_Global import pack_inputs, EC_cell_inputs, pack_parameters, CV_parameters, get_min_station_limit_kW, convert_battery_kWh_to_battery_Np_Ns
from py_Inverter import EC_battery_model_parameters, ac_to_dc_converter_parameters
from py_TSG import operator_enum, time_series_profile, time_series_profile_functions_PYinterface
from py_PSC import Peak_Shave_Control, peak_shave_control_parameters
from load_input_files import load_EC_battery_parameters, convert_from_py_to_cpp_EC_battery_parameters, load_pev_station_charging
from inverter_models import get_inverter_model_A
from size_battery import size_battery_for_XFC_station, write_to_disk_battery_kWh_station_kW_pairs
from PSC_helper import get_time_varying_vals

import pandas as pd
import glob
import json

import numpy as np

#==========================================

def run_bess_sim(station_demand_kW_profile, config):
    
    station_limit_kW = config["battery_inputs"]["station_limit_kW"]
    battery_kWh = config["battery_inputs"]["battery_kWh"]
    init_soc = config["battery_inputs"]["init_soc"]

    #EC_params_file = 'neGraph_peNMC333.txt'
    EC_params_file = 'neGraph_peLFP.txt'
    #EC_params_file = 'neGraph_peNMC532.txt'

    EC_params_path = PROJECT_ROOT / "libs" / "BESS" / "EC_bat_params" / EC_params_file
    load_params = load_EC_battery_parameters(EC_params_path)
    (is_successful_EC_bat, EC_bat_params_dict) = load_params.load()

    if not is_successful_EC_bat:
        ## Raise instead of exit(): exit() inside Streamlit kills the whole server.
        raise RuntimeError(f"Unable to load battery parameters file: {EC_params_path}")

    init_battery_temp_C = 30

    cI = EC_cell_inputs()
    cI = convert_from_py_to_cpp_EC_battery_parameters(EC_bat_params_dict)

    #------------------------------

    pack_params = pack_parameters()
    CV_params = CV_parameters()

    pack_params.throw_runtime_errors = False

    #==================================================================
    #               Critically Important Parameters
    #     max_ramp = max_delta_Amps_cRate/min_delta_timestep_CVI_sec
    #==================================================================
    #******************************************************************
    pack_params.allow_battery_aging = False
    pack_params.battery_aging_use_LLI_in_OCVn_RK4_calculation = False
    pack_params.battery_aging_using_impedance = False

    CV_params.max_timestep_sec = 1
    CV_params.num_consecutive_valid_calcs_to_double_timestep = 20
    CV_params.min_delta_timestep_CVI_sec = 0.001             # 0.0002
    CV_params.max_delta_Amps_cRate = 0.05                    # 0.01
    CV_params.max_number_of_iterations_in_addition_to_ramping_iterations = 5000
    pack_params.ramping_threashold_cRate = 0.00001
    #******************************************************************
    #==================================================================

    #-------------------------------
    # ac_to_dc_converter_parameters
    #-------------------------------

    can_provide_reactive_power = False
    S3kVA_from_max_nominal_P3kW_multiplier = 1.0
    (inv_eff_from_P2_args, inv_pf_from_P3_args) = get_inverter_model_A()

    inverter_params = ac_to_dc_converter_parameters()
    inverter_params.can_provide_reactive_power = can_provide_reactive_power
    inverter_params.S3kVA_from_max_nominal_P3kW_multiplier = S3kVA_from_max_nominal_P3kW_multiplier
    inverter_params.inv_eff_from_P2_args = inv_eff_from_P2_args
    inverter_params.inv_pf_from_P3_args = inv_pf_from_P3_args

    #-----------------------------

    PSC_params = peak_shave_control_parameters()
    PSC_params.battery_UB_soc = 0.90
    PSC_params.battery_LB_soc = 0.10
    PSC_params.adjust_station_threshold_kW_a = 1.0   # threshold_new = a*threshold + b
    PSC_params.adjust_station_threshold_kW_b = 0

    #-----------------------------

    start_unix_time = 0

    #-----------------------------
    # EC_battery_model_parameters
    #-----------------------------
    pack_voltage_V = 2000 
    get_pI = convert_battery_kWh_to_battery_Np_Ns(cI.cell_energy_Wh, cI.Vmax, pack_voltage_V)
    pI = get_pI.get_pack_inputs(battery_kWh)

    EC_params = EC_battery_model_parameters()
    EC_params.init_soc = init_soc
    EC_params.init_battery_temp_C = init_battery_temp_C
    EC_params.cI = cI
    EC_params.pI = pI
    EC_params.pack_params = pack_params
    EC_params.CV_params = CV_params

    PSC_obj = Peak_Shave_Control(start_unix_time, PSC_params, EC_params, inverter_params)
    PSC_obj.update_pack_inputs(pI)

    station_demand_kW = time_series_profile()
    station_demand_kW.timestep_sec = 60
    station_demand_kW.profile = station_demand_kW_profile

    num_timesteps = len(station_demand_kW.profile)
    profile_time_sec = num_timesteps * station_demand_kW.timestep_sec

    profile = []
    for i in range(num_timesteps):
        profile.append(station_limit_kW)
        
    station_threshold_kW = time_series_profile()
    station_threshold_kW.timestep_sec = station_demand_kW.timestep_sec
    station_threshold_kW.profile = profile

    advance_BES_model = True
    PSC_obj.run_BES_control_PYinterface(advance_BES_model, station_demand_kW, station_threshold_kW)

    time_series_functions = time_series_profile_functions_PYinterface()

    soc = PSC_obj.get_BES_SOC()
    BES_discharge_kW = PSC_obj.get_BES_discharge_P3kW()
    BES_discharge_cRate = PSC_obj.get_BES_discharge_cRate()
    net_demand = time_series_functions.A_operator_B(operator_enum.A_minus_B, station_demand_kW, BES_discharge_kW)

    #df = pd.DataFrame()
    #df["sim_time_hours"] = np.arange(0, 24, 1/60)
#    df["station_demand"] = station_demand_kW.profile
#    df["soc"] = soc.profile
#    df["discharge_kW"] = BES_discharge_kW.profile
#    df["discharge_cRate"] = BES_discharge_cRate.profile
#    df["net_demand"] = net_demand.profile
    return net_demand.profile






def get_PEV_station_load_profile(file_name, station_limit_kW):
    load_station_charging = load_pev_station_charging('./PEV_Station_Load_Profiles/' + file_name)
    (is_successful_station_P3akW, pev_station_P3akW_obj) = load_station_charging.load()
    
    if not is_successful_station_P3akW:
        print('Unable to import PEV_Station_Load_Profile for station: {}.'.format(file_name))
        return (False, None)
    
    station_demand_kW = time_series_profile()
    station_demand_kW.timestep_sec = pev_station_P3akW_obj.timestep_sec
    station_demand_kW.profile = pev_station_P3akW_obj.station_P3akW
    
    min_station_limit_kW = get_min_station_limit_kW(station_demand_kW.profile)
    
    if station_limit_kW < min_station_limit_kW:
        print('station_limit_kW is too small.  station_limit_kW: {}  min_station_limit_kW: {}'.format(station_limit_kW, min_station_limit_kW))
        return (False, None)
    
    return (True, station_demand_kW)

#==========================================    


