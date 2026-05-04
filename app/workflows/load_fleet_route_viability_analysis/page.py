import streamlit as st
from pathlib import Path
import sys
import tempfile
import uuid
import pandas as pd
import altair as alt
import plotly.graph_objects as go
import os
import shutil
import numpy
import math
import json
import pydeck as pdk
#import matplotlib.pyplot as plt

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

PATH_TO_DEFAULT_CHARGING_MODELS = PROJECT_ROOT / "default_charging_models"
GENERAL_CBM_PATH = PROJECT_ROOT / "general_CBM"

from app.workflows.load_fleet_route_viability_analysis.cdm_helper import (
    run_CDM_test_run
)

from app.ui_helpers import (
    set_initial_global_variables_in_session_state,
    inject_button_styles,
    load_csv,
    render_logo,
    show_optional_dataframe,
    upload_csv_section,
    generate_user_available_maps_set,
    generate_user_available_osm_pbf_set,
    file_copy_with_checks,
)

from app.workflows.load_fleet_route_viability_analysis.user_friendly_files_process import (
    process_user_friendly_inputs_excel_file_with_sheets,
    process_CDM_outputs_to_prepare_for_ICM,
    copy_inputs_files_into_cdm_inputs_dir_folder_structure,
    process_user_friendly_inputs_from_uf_dataframes
)

from app.validation import (
    validate_ev_types_v2_dataframe,
    EV_TYPES_VTWO_BASE_NAME,
    CHARGER_TYPES_BASE_NAME,
    FLEET_VEHICLES_BASE_NAME,
    LOCATIONS_BASE_NAME,
    TRIPS_BASE_NAME,
    DWELL_CHARGING_BASE_NAME,
    MIDROUTE_CHARGING_BASE_NAME
)

LOGO_PATH = PROJECT_ROOT / "assets" / "CALDERACDM_Logo_Horz.jpg"

st.set_page_config(
    page_title="CalderaFleet",
    page_icon=LOGO_PATH,
    layout="wide",
)

set_initial_global_variables_in_session_state()

inject_button_styles()
render_logo(LOGO_PATH)

def start_over():
    keys_that_persist = set([])
    for key in list(st.session_state.pageCDM_session_state.keys()):
        if( not (key in keys_that_persist) ):
            del st.session_state.pageCDM_session_state[key]

home_col, startover_col, _ = st.columns((1, 1, 2))
with home_col:
    try:
        st.page_link(
            "home.py",
            label="Home",
            icon=":material/home:",
        )
    except Exception:
        st.caption("Home navigation is available when this workflow is opened from the main app.")
with startover_col:
    if( st.button("🔄 Start Over", on_click=start_over, key="start_over_01") ):
        st.rerun()

if "file_uploader_dict" not in st.session_state.pageCDM_session_state:
    st.session_state.pageCDM_session_state["file_uploader_dict"] = dict()
if "user_working_files_set" not in st.session_state.pageCDM_session_state:
    st.session_state.pageCDM_session_state["user_working_files_set"] = set()








######
######
######
######
######
######
def return_to_home():
    try:
        st.page_link(
            "home.py",
            label="Home",
            icon=":material/home:",
        )
    except Exception:
        st.caption("Home navigation is available when this workflow is opened from the main app.")






######
######
######
######
######
######
def do_file_upload( instruction_to_user,
                    name_of_file_to_upload,
                    save_dir,
                    type_file_ext_without_dot,
                    replacement_title="" ):
    
    file_upload_key = (instruction_to_user,name_of_file_to_upload,save_dir,type_file_ext_without_dot)
    uploaded_file_path = Path(save_dir) / name_of_file_to_upload
    
    if( replacement_title == "" ):
        st.subheader("Upload file '"+name_of_file_to_upload+"'")
    else:
        st.subheader(replacement_title)
    os.makedirs(save_dir, exist_ok=True)
    
    ###################
    # Upload the file #
    ###################
    uploaded_file = st.file_uploader(
        instruction_to_user,
        type=type_file_ext_without_dot
    )
    
    ## Message showing the current uploaded file
    if uploaded_file is not None:
        st.success( "Uploaded file:  "+str(uploaded_file.name) )
        # Save uploaded file to where it goes.
        with open(uploaded_file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
    else:
        st.error( "Uploaded file:  "+str(None) )
    
    # Button for the user to acknowledge that this is the file they wanted to upload.
    if st.button("Verify Selection",key=str(file_upload_key), disabled=(uploaded_file is None)):
        if uploaded_file is not None:
            st.session_state.pageCDM_session_state["file_uploader_dict"][file_upload_key] = uploaded_file.getvalue()
    
    # If the user successfully uploaded and acknowledged it, then we return true.
    if( file_upload_key in st.session_state.pageCDM_session_state["file_uploader_dict"] ):
        st.session_state.pageCDM_session_state["user_working_files_set"].add(uploaded_file_path)
        return True
    
    # Otherwise we return false.
    return False







######
######
######
######
######
######
def load_EVSE_types_and_levels( cdm_inputs_dir ):
    evse_df = pd.read_csv(
        os.path.join( cdm_inputs_dir, "charging_models", "EVSE_inputs.csv" ),
        header=0,             # row number to use as column names
        index_col = False,    # column to use as index
        sep=",",             # delimiter ("," is default)
        keep_default_na = False
    )
    # EVSE_type
    # EVSE_level
    # EVSE_phase_connection
    # AC/DC_power_limit_kW
    # AC/DC_voltage_limits_V
    # AC/DC_current_limit_A
    # standby_real_power_kW
    # standby_reactive_power_kVAR
    evsetype_to_level_map = evse_df.set_index("EVSE_type")["EVSE_level"].to_dict()
    return evsetype_to_level_map





######
######
######
######
######
######
def load_EV_types_and_data( cdm_inputs_dir ):
    ev_df = pd.read_csv(
        os.path.join( cdm_inputs_dir, "charging_models", "EV_inputs.csv" ),
        header=0,             # row number to use as column names
        index_col = False,    # column to use as index
        sep=",",             # delimiter ("," is default)
        keep_default_na = False
    )
    # EV_type,
    # battery_chemistry,
    # usable_battery_size_kWh,
    # range_miles,
    # efficiency_Wh/Mile,
    # AC_charge_rate_kW,
    # DCFC_capable,
    # max_c_rate,
    # pack_voltage_at_peak_power_V
    evtype_to_batterysizekWh_map = ev_df.set_index("EV_type")["usable_battery_size_kWh"].to_dict()
    evtype_to_whpermile_map = ev_df.set_index("EV_type")["efficiency_Wh/Mile"].to_dict()
    return evtype_to_batterysizekWh_map,evtype_to_whpermile_map








######
######
######
######
######
######
def load_station_ids_array( cdm_inputs_dir ):
    stations_df = pd.read_csv(
        os.path.join( cdm_inputs_dir, "topology", "station.csv" ),
        header=0,             # row number to use as column names
        index_col = False,    # column to use as index
        sep=",",             # delimiter ("," is default)
        keep_default_na = False
    )
    return stations_df["station_id"].tolist()















######
######
######
######
######
######
#  global.json
def create_global_json_file( cdm_inputs_dir, ce_class_names_list, timestep_selection_sec, evsetype_to_level_map ):
    global_json_dict = dict()
    global_json_dict["simulation_timestep_sec"] = timestep_selection_sec
    global_json_dict["simulation_start_unix_time"] = 0
    global_json_dict["Mon_at_midnight_unix_time"] = 0
    global_json_dict["is_weekly_not_daily_cycle"] = True
    global_json_dict["bid_forecast_horizon_hrs"] = 24
    global_json_dict["seed"] = 53
    global_json_dict["CE_classes_to_load"] = []
    for ceclassname in ce_class_names_list:
         global_json_dict["CE_classes_to_load"].append(ceclassname)
    global_json_dict["station_agent_inputs"] = dict({
        "min_time_gap_between_CE_sec": 45,
        "send_CEs_to_ICM_lead_time_sec": 300
    })
    global_json_dict["SE_type_inputs"] = dict()
    for evsetype in evsetype_to_level_map:
        is_AC = ( evsetype_to_level_map[evsetype] == "L1" or evsetype_to_level_map[evsetype] == "L2" )
        global_json_dict["SE_type_inputs"][evsetype] = dict({
            "CE_bid_time_step_sec": 300,
            "rank_CE_bid__num_subbins_in_each_bid_time_step": 5,
            "rank_CE_bid__num_subbins_in_each_kWh_time_step": 5,
            "rank_CE_bid__end_charge_profile_as_ratio_of_peak": 0.5,
            "rank_CE_bid__end_max_charge_time_multiplier_start_soc_PkW": 0.7,
            "rank_CE_bid__end_average_charge_power_multiplier_start_soc_PkW": 0.7,
            "rank_CE_bid__use_acE_not_dcE": is_AC,
            "rank_CE_bid__use_P1_not_P2_for_dc": False
        })
    with open( os.path.join( cdm_inputs_dir, "global.json" ), 'w') as json_file:
        json.dump(global_json_dict, json_file, indent=4)







######
######
######
######
######
######
# CBM files
def create_CBM_files( cdm_inputs_dir ):
    source_dir = GENERAL_CBM_PATH
    destination_dir = os.path.join( cdm_inputs_dir, "CBM", "general_CBM" )
    shutil.copytree(source_dir, destination_dir, dirs_exist_ok=True)







######
######
######
######
######
######
# Costs files
def create_costs_files( cdm_inputs_dir, evsetypes_to_level_map ):
        ### For now I'm hard-coding these.
        cost_of_time_when_driving_usd_per_min = 1.00
        cost_of_wear_and_tear_usd_per_mile = 0.05
        cost_of_extra_inconvenience_usd_per_min = 0.25
        LB__cost_per_min_usd = 0.05 + 25.00 ### <--- Adding extra cost-per-minute to incentivize departing 
                                            ###      public chargers as soon as sufficient charge is reached.
        LB__cost_per_kWh_usd = 0.10
        LB__connection_cost_usd = 0.00
        UB__cost_per_min_usd = 1.00 + 25.00 ### <--- Adding extra cost-per-minute to incentivize departing 
                                            ###      public chargers as soon as sufficient charge is reached.
        UB__cost_per_kWh_usd = 2.00
        UB__connection_cost_usd = 5.00
        additional_fixed_cost_usd = 1.0
        power_limit_kW = 9000.0
        costs_dir = os.path.join( cdm_inputs_dir, "costs" )
        os.makedirs(costs_dir, exist_ok=True)
        
        #####
        #####
        ## Writing 'ceclasses_overhead_costs.csv'
        data = {
            "CE_class": [],
            "cost_of_time_when_driving_usd_per_min": [],
            "cost_of_wear_and_tear_usd_per_mile": [],
            "cost_of_extra_inconvenience_usd_per_min": []
        }
        col_titles = [
            "CE_class",
            "cost_of_time_when_driving_usd_per_min",
            "cost_of_wear_and_tear_usd_per_mile",
            "cost_of_extra_inconvenience_usd_per_min"
        ]
        data["CE_class"].append("Default")
        data["cost_of_time_when_driving_usd_per_min"].append(cost_of_time_when_driving_usd_per_min)
        data["cost_of_wear_and_tear_usd_per_mile"].append(cost_of_wear_and_tear_usd_per_mile)
        data["cost_of_extra_inconvenience_usd_per_min"].append(cost_of_extra_inconvenience_usd_per_min)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"ceclasses_overhead_costs.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'evse_costs_simpleA.csv'
        data = {
            "EVSE_type": [],
            "cost_per_min_usd": [],
            "cost_per_kWh_usd": [],
            "connection_cost_usd": []
        }
        col_titles = [
            "EVSE_type",
            "cost_per_min_usd",
            "cost_per_kWh_usd",
            "connection_cost_usd"
        ]
        for evsetype in evsetypes_to_level_map:
            data["EVSE_type"].append(evsetype)
            data["cost_per_min_usd"].append(UB__cost_per_min_usd)
            data["cost_per_kWh_usd"].append(UB__cost_per_kWh_usd)
            data["connection_cost_usd"].append(UB__connection_cost_usd)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"evse_costs_simpleA.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'evse_costs_simpleB_lower_bound.csv'
        data = {
            "EVSE_type": [],
            "cost_per_min_usd": [],
            "cost_per_kWh_usd": [],
            "connection_cost_usd": []
        }
        col_titles = [
            "EVSE_type",
            "cost_per_min_usd",
            "cost_per_kWh_usd",
            "connection_cost_usd"
        ]
        for evsetype in evsetypes_to_level_map:
            data["EVSE_type"].append(evsetype)
            data["cost_per_min_usd"].append(LB__cost_per_min_usd)
            data["cost_per_kWh_usd"].append(LB__cost_per_kWh_usd)
            data["connection_cost_usd"].append(LB__connection_cost_usd)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"evse_costs_simpleB_lower_bound.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'evse_costs_simpleB_upper_bound.csv'
        data = {
            "EVSE_type": [],
            "cost_per_min_usd": [],
            "cost_per_kWh_usd": [],
            "connection_cost_usd": []
        }
        col_titles = [
            "EVSE_type",
            "cost_per_min_usd",
            "cost_per_kWh_usd",
            "connection_cost_usd"
        ]
        for evsetype in evsetypes_to_level_map:
            data["EVSE_type"].append(evsetype)
            data["cost_per_min_usd"].append(UB__cost_per_min_usd)
            data["cost_per_kWh_usd"].append(UB__cost_per_kWh_usd)
            data["connection_cost_usd"].append(UB__connection_cost_usd)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"evse_costs_simpleB_upper_bound.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'evse_costs_simpleC_lower_bound.csv'
        data = {
            "EVSE_type": [],
            "cost_per_min_usd": [],
            "cost_per_kWh_usd": [],
            "connection_cost_usd": []
        }
        col_titles = [
            "EVSE_type",
            "cost_per_min_usd",
            "cost_per_kWh_usd",
            "connection_cost_usd"
        ]
        for evsetype in evsetypes_to_level_map:
            data["EVSE_type"].append(evsetype)
            data["cost_per_min_usd"].append(LB__cost_per_min_usd)
            data["cost_per_kWh_usd"].append(LB__cost_per_kWh_usd)
            data["connection_cost_usd"].append(LB__connection_cost_usd)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"evse_costs_simpleC_lower_bound.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'evse_costs_simpleC_upper_bound.csv'
        data = {
            "EVSE_type": [],
            "cost_per_min_usd": [],
            "cost_per_kWh_usd": [],
            "connection_cost_usd": []
        }
        col_titles = [
            "EVSE_type",
            "cost_per_min_usd",
            "cost_per_kWh_usd",
            "connection_cost_usd"
        ]
        for evsetype in evsetypes_to_level_map:
            data["EVSE_type"].append(evsetype)
            data["cost_per_min_usd"].append(UB__cost_per_min_usd)
            data["cost_per_kWh_usd"].append(UB__cost_per_kWh_usd)
            data["connection_cost_usd"].append(UB__connection_cost_usd)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"evse_costs_simpleC_upper_bound.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'station_overhead_costs.csv'
        #station_id,additional_fixed_cost_usd
        #-1,1.0
        data = {
            "station_id": [],
            "additional_fixed_cost_usd": []
        }
        col_titles = [
            "station_id",
            "additional_fixed_cost_usd"
        ]
        data["station_id"].append(-1)
        data["additional_fixed_cost_usd"].append(additional_fixed_cost_usd)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"station_overhead_costs.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'station_power_limits_simpleC.csv'
        #station_id,power_limit_kW
        #-1,3000.0
        data = {
            "station_id": [],
            "power_limit_kW": []
        }
        col_titles = [
            "station_id",
            "power_limit_kW"
        ]
        data["station_id"].append(-1)
        data["power_limit_kW"].append(power_limit_kW)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"station_power_limits_simpleC.csv"), index=False)










######
######
######
######
######
######
# Station Usage files
def create_station_usage_files( cdm_inputs_dir, station_ids_array, ce_class_to_id_map, evsetypes_to_level_map ):
    write_to_dir = os.path.join( cdm_inputs_dir, "station_usage", "LD_HPC" )
    os.makedirs(write_to_dir, exist_ok=True)
    
    #####
    #####
    ## Writing 'station_usage_base.csv'
    station_usage_base_file = os.path.join( write_to_dir, "station_usage_base.csv" )
    with open(station_usage_base_file, 'w') as f:
        f.write("Mon_at_midnight_offset_sec,0,,,\n")
        f.write("time_slice_gap_sec,21600,,,\n")
        f.write("station_ids,Base Usage Data,,,\n")
        for i in station_ids_array:
            f.write(str(i))
            for j in range(0,28):
                f.write(",1")
            f.write("\n")
    
    #####
    #####
    ## Writing 'station_usage_results.json'
    ce_class_id_list = []
    for ceclass in ce_class_to_id_map:
        ce_class_id_list.append( ce_class_to_id_map[ceclass] )
    station_usage_results_json_list = [
        dict({ 
            "CE_class_ids": ce_class_id_list,
            "SE_type_weights": []
        })
    ]
    n_AC_chargers = 0
    n_DC_chargers = 0
    for evsetype in evsetypes_to_level_map:
        level = evsetypes_to_level_map[evsetype]
        if( level == "L1" or level == "L2" ):
            n_AC_chargers += 1
        else:
            n_DC_chargers += 1
    base_unit = 1.0 / (n_DC_chargers*2 + n_AC_chargers)
    for evsetype in evsetypes_to_level_map:
        level = evsetypes_to_level_map[evsetype]
        if( level == "L1" or level == "L2" ):
            station_usage_results_json_list[0]["SE_type_weights"].append( dict({
                    "SE_type": evsetype,
                    "weight": base_unit
                })
            )
        else:
            station_usage_results_json_list[0]["SE_type_weights"].append( dict({
                    "SE_type": evsetype,
                    "weight": 2*base_unit
                })
            )
    station_usage_results_file = os.path.join( write_to_dir, "station_usage_results.json")
    with open( station_usage_results_file, 'w') as f:
        json.dump(station_usage_results_json_list, f, indent=4)







######
######
######
######
######
######
#  CE_class/<ce_class_name>/CE_class_inputs.json
#  CE_class/<ce_class_name>/energy_vs_time.csv
def create_CE_class_inputs_json_files( cdm_inputs_dir,
                                       ce_class_names_list,
                                       ce_class_to_id_map,
                                       ce_class_to_evtype_map,
                                       evtype_to_batterysizekWh_map,
                                       evtype_to_whpermile_map,
                                       evsetypes_to_level_map ):
    ce_class_dir = os.path.join( cdm_inputs_dir, "CE_class" )
    for ce_class_name in ce_class_names_list:
        sub_ce_class_dir = os.path.join( ce_class_dir, ce_class_name )
        ## energy_vs_time.csv (Not used with agent-itineraries, so just put in bogus numbers)
        with open( os.path.join( sub_ce_class_dir, "energy_vs_time.csv" ), "w") as f:    
            f.write("time_step_sec,86400,1-day in seconds" + "\n")
            f.write("curve,," + "\n")
            f.write("10000.00,," + "\n")
            f.write("10000.00,," + "\n")
            f.write("10000.00,," + "\n")
            f.write("10000.00,," + "\n")
            f.write("10000.00,," + "\n")
            f.write("10000.00,," + "\n")
            f.write("10000.00,," + "\n")
        ## CE_class_inputs.json
        CE_class_inputs_json_dict = dict()
        CE_class_inputs_json_dict["CE_class_id"] = ce_class_to_id_map[ce_class_name]
        CE_class_inputs_json_dict["CE_class_type"] = "PUBLIC" 
        pev_type = ce_class_to_evtype_map[ce_class_name]
        CE_class_inputs_json_dict["PEV_type"] = pev_type
        CE_class_inputs_json_dict["pev_battery_kWh"] = evtype_to_batterysizekWh_map[pev_type]
        CE_class_inputs_json_dict["watt_hour_per_mile"] = evtype_to_whpermile_map[pev_type]
        CE_class_inputs_json_dict["num_bids_to_consider_for_scheduling"] = 1000
        CE_class_inputs_json_dict["CBM_model"] = "general_CBM"
        CE_class_inputs_json_dict["station_usage_model"] = "LD_HPC"
        CE_class_inputs_json_dict["SE_types_to_charge_at"] = []
        for evse_type in evsetypes_to_level_map:
            level = evsetypes_to_level_map[evse_type]
            if( level == "L1" ):
                min_net_charge_kWh = 1
            elif( level == "L2" ):
                min_net_charge_kWh = 5
            else:
                min_net_charge_kWh = 10
            CE_class_inputs_json_dict["SE_types_to_charge_at"].append(
                dict({
                    "SE_type": evse_type,
                    "min_net_charge_kWh": min_net_charge_kWh,
                    "step_3b_partial_charge_threashold": 0.9
                })
            )
        CE_class_inputs_json_dict["average_energy_per_charge_kWh"] = 50.0
        CE_class_inputs_json_dict["fraction_of_fleet"] = 1.0
        with open( os.path.join( sub_ce_class_dir, "CE_class_inputs.json" ), 'w') as json_file:
            json.dump(CE_class_inputs_json_dict, json_file, indent=4)














######
######
######
######
######
######
def create_CE_class_folders( cdm_inputs_dir ):
    
    ## Read in inputs/combined_itineraries/itinerary_move_events_v2.csv
    ##  and then determine the different EV_types that are in there.
    ##  Then, each EV_type becomes its own CE_class.
    ##  Then, we create the appropriate CE_classes folders.
    
    primary_MoveEv_df = pd.read_csv(
        os.path.join( cdm_inputs_dir, "combined_itineraries", "itinerary_move_events_v2.csv" ),
        header=0,             # row number to use as column names
        index_col = False,    # column to use as index
        sep=",",             # delimiter ("," is default)
        keep_default_na = False
    )
    # Grouping the lines of move events by their EV_type.
    grouped = primary_MoveEv_df.groupby("PEV_type")
    ev_type_names_list = list(set(grouped.groups.keys()))
    ce_class_names_list = ev_type_names_list.copy()  ## <--- for now I'm making them the same but that could change.
    ce_class_to_evtype_map = dict()
    for ii,ce_class_name in enumerate(ce_class_names_list):
        ce_class_to_evtype_map[ce_class_name] = ev_type_names_list[ii]
    ce_class_to_id_map = dict()
    for ii,ce_class_name in enumerate(ce_class_names_list):
        ce_class_to_id_map[ce_class_name] = ii+1
    
    # Creating a different dataframe for each group (or CE_class)
    sub_MoveEv_dfs = {name: group for name, group in grouped}
    for ceclassname,sub_df in sub_MoveEv_dfs.items():
        out_dir = os.path.join( cdm_inputs_dir, "itineraries", ceclassname )
        os.makedirs(out_dir, exist_ok=True)
        out_file_full_path = os.path.join( out_dir, "itinerary_move_events_v2.csv" )
        sub_df.to_csv( out_file_full_path, index=False )
    
    primary_initialSOC_df = pd.read_csv(
        os.path.join( cdm_inputs_dir, "combined_itineraries", "itinerary_initial_socs_v2.csv" ),
        header=0,             # row number to use as column names
        index_col = False,    # column to use as index
        sep=",",             # delimiter ("," is default)
        keep_default_na = False
    )
    sub_initialSOC_dfs = dict()
    for ceclassname,sub_df in sub_MoveEv_dfs.items():
        itinerary_names = sub_df["itinerary_name"]
        sub_initialSOC_dfs[ceclassname] = primary_initialSOC_df[
            primary_initialSOC_df["itinerary_name"].isin(itinerary_names)
        ]
    for ceclassname,sub_df in sub_initialSOC_dfs.items():
        out_dir = os.path.join( cdm_inputs_dir, "itineraries", ceclassname )
        os.makedirs(out_dir, exist_ok=True)
        out_file_full_path = os.path.join( out_dir, "itinerary_initial_socs_v2.csv" )
        sub_df.to_csv( out_file_full_path, index=False )
    
    primary_finalSOC_df = pd.read_csv(
        os.path.join( cdm_inputs_dir, "combined_itineraries", "itinerary_target_final_socs_v2.csv" ),
        header=0,             # row number to use as column names
        index_col = False,    # column to use as index
        sep=",",             # delimiter ("," is default)
        keep_default_na = False
    )
    sub_finalSOC_dfs = dict()
    for ceclassname,sub_df in sub_MoveEv_dfs.items():
        itinerary_names = sub_df["itinerary_name"]
        sub_finalSOC_dfs[ceclassname] = primary_finalSOC_df[
            primary_finalSOC_df["itinerary_name"].isin(itinerary_names)
        ]
    for ceclassname,sub_df in sub_finalSOC_dfs.items():
        out_dir = os.path.join( cdm_inputs_dir, "itineraries", ceclassname )
        os.makedirs(out_dir, exist_ok=True)
        out_file_full_path = os.path.join( out_dir, "itinerary_target_final_socs_v2.csv" )
        sub_df.to_csv( out_file_full_path, index=False )
    
    # Remove caches directory if it exists, so that any old cache files are cleared
    # in case the inputs are different now.
    caches_dir = os.path.join( cdm_inputs_dir, "itin_caches" )
    if os.path.exists(caches_dir):
        shutil.rmtree(caches_dir)
    
    # Finish making the CE_class directories in the other places they are needed.
    for ceclassname in ce_class_names_list:
        ##### os.makedirs(os.path.join( cdm_inputs_dir, "CBM", ceclassname ), exist_ok=True)
        os.makedirs(os.path.join( cdm_inputs_dir, "CE_class", ceclassname ), exist_ok=True)
        os.makedirs(os.path.join( cdm_inputs_dir, "itin_caches", ceclassname ), exist_ok=True)
    ## Make one more CBM folder that we will use unless we use a unique one.
    os.makedirs(os.path.join( cdm_inputs_dir, "CBM", "general_CBM" ), exist_ok=True)

    return ce_class_names_list, ce_class_to_id_map, ce_class_to_evtype_map















######
######
######
######
######
######

# The list of files we will upload:
#    EV_inputs.csv
#    EVSE_inputs.csv
#    station.csv
#    SE.csv
#    itinerary_initial_socs_v2.csv         ## <--- all itineraries combined (a.k.a. all vehicle-types or CE_classes combined)
#    itinerary_target_final_socs_v2.csv    ## <--- all itineraries combined (a.k.a. all vehicle-types or CE_classes combined)
#    itinerary_move_events_v2.csv          ## <--- all itineraries combined (a.k.a. all vehicle-types or CE_classes combined)
# Then: 
#    Analyze the move_events file, and separate the itinerary_*.csv files into multiple CE_classes, one for each EV type.
#    Generate the list of CE_class names
#    Make a folder named after the CE_class in each of these new directories:
#       CBM
#       CE_class
#       itin_caches
#       itineraries
#    Put these files where they go:
#          charging_models/EV_inputs.csv
#          charging_models/EVSE_inputs.csv
#          topology/SE.csv
#          topology/station.csv
#    Prespare or Auto-generate the following files:
#          CBM/<ce_class_name>/___all_the_CBM_files____
#          CE_class/<ce_class_name>/CE_class_inputs.json
#          CE_class/<ce_class_name>/energy_vs_time.csv
#          costs/___all_the_costs_files____
#          global.json
#          itineraries/<ce_class_name>/itinerary_initial_socs_v2.csv
#          itineraries/<ce_class_name>/itinerary_target_final_socs_v2.csv
#          itineraries/<ce_class_name>/itinerary_move_events_v2.csv
#          station_usage/LD_HPC/station_usage_base.csv
#          station_usage/LD_HPC/station_usage_results.json


st.divider()
st.title("Fleet Route Viability Analysis")
st.divider()
st.text("Running an agent-based simulation with Caldera CDM to track individual vehicles " \
        "along each of their routes to ensure vehicles can complete them with sufficient "
        "battery capacity, energy levels, and available charging.")
st.divider()
with st.sidebar:
    
    ### FOR DEBUGGING vvvvv
    st.divider()
    st.text("Temp dir:   "+str(st.session_state.workspace_temp_dir))
    st.divider()
    ### FOR DEBUGGING ^^^^^
    
    st.header("Input Upload and Parameter Set")
    st.caption("Upload required files and set parameters before running the simulation.")

uf_inputs_dir = st.session_state.cdm_inputs_uf_dir
simplecsv_inputs_dir = st.session_state.cdm_inputs_simplecsv_dir
cdm_inputs_dir = st.session_state.cdm_inputs_dir
cdm_outputs_dir = st.session_state.cdm_outputs_dir
foricm_outputs_dir = st.session_state.cdm_foricm_outputs_dir
charging_models_dir = cdm_inputs_dir / "charging_models"
charging_models_dir.mkdir(parents=True, exist_ok=True)

def choose_user_friendly_or_orig_format(mode: str):
    st.session_state.pageCDM_session_state["CDM_user_friendly_or_orig_files_upload"] = mode

with st.sidebar:

    st.subheader("Press the button below to begin uploading the input file.")
    col_02, = st.columns(1)
    with col_02:
        st.button(
            "Upload Inputs: One Excel File With Sheets",
            use_container_width=True,
            on_click=choose_user_friendly_or_orig_format,
            args=("USER_FRIENDLY_ONE_EXCEL_FILE",),
            disabled=False)

    if( "CDM_user_friendly_or_orig_files_upload" not in st.session_state.pageCDM_session_state ):
        st.stop()  # don't render the rest until they choose

    if( st.session_state.pageCDM_session_state["CDM_user_friendly_or_orig_files_upload"] == "USER_FRIENDLY_ONE_EXCEL_FILE" ):
        
        # "cdm_agent_itins_sim_uf_inputs.xlsx"
        
        file_to_upload = "cdm_agent_itins_sim_uf_inputs.xlsx"
        save_dir = uf_inputs_dir
        success = do_file_upload( "Upload a '.xlsx' file.", \
                                  file_to_upload, \
                                  save_dir, \
                                  "xlsx",
                                  replacement_title="Please upload a '.xlsx' file containing the simulation inputs. " \
                                                    "The format that this file must conform to is described <here>." )
        if( success ):
            st.session_state.pageCDM_session_state["uf_combined_upfile01"] = file_to_upload
        
        all_uf_combined_files_uploaded = (
            "uf_combined_upfile01" in st.session_state.pageCDM_session_state
        )
        if( all_uf_combined_files_uploaded ):
            
            if( "dict_with_uf_dataframes" not in st.session_state.pageCDM_session_state ):
                st.session_state.pageCDM_session_state["dict_with_uf_dataframes"] = \
                            process_user_friendly_inputs_excel_file_with_sheets( simplecsv_inputs_dir,
                                                                               PATH_TO_DEFAULT_CHARGING_MODELS,
                                                                               os.path.join( uf_inputs_dir, "cdm_agent_itins_sim_uf_inputs.xlsx" ) )
                copy_inputs_files_into_cdm_inputs_dir_folder_structure( simplecsv_inputs_dir, cdm_inputs_dir )

            st.session_state.pageCDM_session_state["inputs_uploaded_and_processed"] = True

    else:
        print("Error. should be 'USER_FRIENDLY_ONE_EXCEL_FILE'.")
        exit()

if( "inputs_uploaded_and_processed" not in st.session_state.pageCDM_session_state or \
     st.session_state.pageCDM_session_state["inputs_uploaded_and_processed"] == False ):
    st.stop()

## Load stations and move events dataframes, for use below.
stations_df = pd.read_csv(
    os.path.join( cdm_inputs_dir, "topology", "station.csv" ),
    header=0,             # row number to use as column names
    index_col = False,    # column to use as index
    sep=",",             # delimiter ("," is default)
    keep_default_na = False
)
move_events_df = pd.read_csv(
    os.path.join( cdm_inputs_dir, "combined_itineraries", "itinerary_move_events_v2.csv" ),
    header=0,             # row number to use as column names
    index_col = False,    # column to use as index
    sep=",",             # delimiter ("," is default)
    keep_default_na = False
)


#############################################
### Determine the number of days of the   ###
### simulation based on 'move_events_df'  ###
#############################################
# PEV_type,itinerary_name,leg_start_time_sec,leg_end_time_sec,destination_type,EVSE_available_at_destination,start_long,start_lat,end_long,end_lat
min_start_time_sec = move_events_df["leg_start_time_sec"].to_numpy().min()
max_end_time_sec = move_events_df["leg_end_time_sec"].to_numpy().max()
approx_sim_n_days = int( numpy.ceil( (max_end_time_sec - min_start_time_sec)/(24.0*3600.0) ) )

















###################################
###################################
###################################
##       Inputs Summary          ##
###################################
###################################
###################################

st.title("Inputs Summary")

#############################################
### Collect all the lon,lat pairs of all  ###
### the move-events and then plot them. #####
#############################################
st.subheader("Map of routes locations:")
lon_lat_pairs_set = set()
stations_long = stations_df["long"].to_list()
stations_lat = stations_df["lat"].to_list()
start_long = move_events_df["start_long"].to_list()
start_lat = move_events_df["start_lat"].to_list()
end_long = move_events_df["end_long"].to_list()
end_lat = move_events_df["end_lat"].to_list()
for kkk in range(0,len(stations_df)):
    ## We only add the station location if it's not at lat,lon (0.0,0.0) which we ignore.
    if( numpy.abs( stations_long[kkk] - 0.0 ) > 1e-9 and numpy.abs( stations_lat[kkk] - 0.0 ) > 1e-9 ):
        lon_lat_pairs_set.add( (stations_long[kkk],stations_lat[kkk]) )
for kkk in range(0,len(move_events_df)):
    lon_lat_pairs_set.add( (start_long[kkk],start_lat[kkk]) )
    lon_lat_pairs_set.add( (end_long[kkk],end_lat[kkk]) )
lons_arr = []
lats_arr = []
for lonlatpair in lon_lat_pairs_set:
    lons_arr.append(lonlatpair[0])
    lats_arr.append(lonlatpair[1])
newlonlats_data_dict = dict({ "lat":lats_arr,"lon":lons_arr })
newlonlats_df = pd.DataFrame.from_dict(newlonlats_data_dict)

# ####
# #### Map Option 1
# ####
# st.map(newlonlats_df, size=150)

####
#### Map Option 2
####
def get_zoom(df, lat_col="lat", lon_col="lon", padding=0.2):
    lat_range = df[lat_col].max() - df[lat_col].min()
    lon_range = df[lon_col].max() - df[lon_col].min()
    max_range = 2.25*max(lat_range, lon_range) + padding
    zoom = math.log2(360 / max_range)
    return max(0, min(20, round(zoom, 1)))  # clamp between 0-20
scatter_layer = pdk.Layer(
    "ScatterplotLayer",
    data=newlonlats_df,
    get_position=["lon", "lat"],
    get_radius=150,
    radius_min_pixels=9,
    radius_max_pixels=9,
    get_fill_color=[0, 0, 255],
)
view = pdk.ViewState(
    latitude=newlonlats_df["lat"].mean(),
    longitude=newlonlats_df["lon"].mean(),
    zoom=get_zoom(newlonlats_df),
)
st.pydeck_chart(
    pdk.Deck(
        layers=[scatter_layer],
        initial_view_state=view,
        map_style="light",   # light mode
    )
)


#############################################
#############################################
#############################################

station_ids_array = load_station_ids_array( cdm_inputs_dir )

# Separate the Move events file (and associated soc files) into
# each CE_class, and build the CE_class folders.
ce_class_names_list, ce_class_to_id_map, ce_class_to_evtype_map = create_CE_class_folders( cdm_inputs_dir )

#############################################
#############################################
#############################################

####
## Display some information about uploaded data
## and allow the user to adjust it if they want.
####

## --- helper function ---
def create_temporary_copy_veh_types_dataframe_with_range_added( veh_types_df ):
    vdfcpy = veh_types_df.copy()
    vdfcpy["Estimated range (miles)"] = vdfcpy["battery_size_kWh"] * vdfcpy["efficiency_miles_per_kWh"]
    return vdfcpy

## --- helper functino ---
def create_temporary_copy_dwell_or_midroute_charging_dataframe_with_location_names_added( chdf, locations_df ):
    locid_to_shortname_dict = locations_df.set_index("location_id")["short_description"].to_dict()
    chdfcpy = chdf.copy()
    loc_ids_list = chdf["location_id"].tolist()
    short_desc_list = [locid_to_shortname_dict[lid] for lid in loc_ids_list]
    LOCATION_SHORT_NAME_COL_NAME = "location"
    chdfcpy[LOCATION_SHORT_NAME_COL_NAME] = short_desc_list
    # Setting the order of the columns
    col_titles_order = [
        "location_id",
        LOCATION_SHORT_NAME_COL_NAME,
        "EVSE_type",
        "number_of_ports"
    ]
    chdfcpy = chdfcpy.reindex(columns=col_titles_order)
    return chdfcpy

## --- helper functino ---
def create_temporary_copy_trips_dataframe_with_location_names_added( tripsdf, locations_df ):
    locid_to_shortname_dict = locations_df.set_index("location_id")["short_description"].to_dict()
    tripsdfcopy = tripsdf.copy()
    departure_loc_ids_list = tripsdf["departure_location_id"].tolist()
    arrival_loc_ids_list = tripsdf["arrival_location_id"].tolist()
    dep_locs_short_names_list = [locid_to_shortname_dict[lid] for lid in departure_loc_ids_list]
    arr_locs_short_names_list = [locid_to_shortname_dict[lid] for lid in arrival_loc_ids_list]
    DEP_LOC_NAME_COL_NAME = "departure_location"
    ARR_LOC_NAME_COL_NAME = "arrival_location"
    tripsdfcopy[DEP_LOC_NAME_COL_NAME] = dep_locs_short_names_list
    tripsdfcopy[ARR_LOC_NAME_COL_NAME] = arr_locs_short_names_list
    # Setting the order of the columns
    col_titles_order = [
        "vehicle_id",
        "departure_location_id",
        DEP_LOC_NAME_COL_NAME,
        "departure_time",
        "arrival_location_id",
        ARR_LOC_NAME_COL_NAME,
        "arrival_time"
    ]
    tripsdfcopy = tripsdfcopy.reindex(columns=col_titles_order)
    return tripsdfcopy

show_optional_dataframe(
    checkbox_label="Show '"+EV_TYPES_VTWO_BASE_NAME+"' Data",
    subheader=EV_TYPES_VTWO_BASE_NAME,
    df=create_temporary_copy_veh_types_dataframe_with_range_added(
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][EV_TYPES_VTWO_BASE_NAME]
        ),
    checked=False
)
show_optional_dataframe(
    checkbox_label="Show '"+CHARGER_TYPES_BASE_NAME+"' Data",
    subheader=CHARGER_TYPES_BASE_NAME,
    df=st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][CHARGER_TYPES_BASE_NAME],
    checked=False
)
show_optional_dataframe(
    checkbox_label="Show '"+FLEET_VEHICLES_BASE_NAME+"' Data",
    subheader=FLEET_VEHICLES_BASE_NAME,
    df=st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][FLEET_VEHICLES_BASE_NAME],
    checked=False
)
show_optional_dataframe(
    checkbox_label="Show '"+LOCATIONS_BASE_NAME+"' Data",
    subheader=LOCATIONS_BASE_NAME,
    df=st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][LOCATIONS_BASE_NAME],
    checked=False
)
show_optional_dataframe(
    checkbox_label="Show '"+TRIPS_BASE_NAME+"' Data",
    subheader=TRIPS_BASE_NAME,
    df=create_temporary_copy_trips_dataframe_with_location_names_added(
        st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][TRIPS_BASE_NAME],
        st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][LOCATIONS_BASE_NAME]
    ),
    checked=False
)
show_optional_dataframe(
    checkbox_label="Show '"+DWELL_CHARGING_BASE_NAME+"' Data",
    subheader=DWELL_CHARGING_BASE_NAME,
    df=create_temporary_copy_dwell_or_midroute_charging_dataframe_with_location_names_added(
        st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME],
        st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][LOCATIONS_BASE_NAME]
    ),
    checked=False
)
if( MIDROUTE_CHARGING_BASE_NAME in st.session_state.pageCDM_session_state["dict_with_uf_dataframes"] and \
    st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME] is not None ):
    show_optional_dataframe(
        checkbox_label="Show '"+MIDROUTE_CHARGING_BASE_NAME+"' Data",
        subheader=MIDROUTE_CHARGING_BASE_NAME,
        df=create_temporary_copy_dwell_or_midroute_charging_dataframe_with_location_names_added(
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME],
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][LOCATIONS_BASE_NAME]
        ),
        checked=False
    )










#############################
#############################
#############################
##   INPUTS ADJUSTMENHT    ##
#############################
#############################
#############################

st.title("Inputs Adjustment")

##
##
## TODO: What should the user be able to edit in the GUI?
##
##  (1) The battery sizes of the vehicle-types
##  (2) The starting-SOC of each vehicle.
##  (3) The vehicle-type of each vehicle
##  (4) The number of ports at each location or station
##  (5) Add or remove ports or station or station location
##
##

#####################################################################
### Making a selection box for the user to select the map option. ###
#####################################################################

sel0 = "-- Select Value to Modify --"
sel1 = "Vehicle-Type Characteristics"
sel2 = "Vehicle Initial State Of Charge (SOC)"
sel3 = "Vehicle-Type Of Fleet Vehicle"
sel4 = "Station Charger Types and Port Counts"
values_types_to_modify_options = [
    sel0,sel1,sel2,sel3,sel4
]
val_to_modify_selection = st.selectbox(
    "Select Value to Modify:",
    values_types_to_modify_options,
    index=0  # default index
)

#####################################################
### Show Different Options Depending On Selection ###
#####################################################

# -- helper function --
def reprocess_inputs_after_inputs_adjustment():
    #########################
    #########################
    process_user_friendly_inputs_from_uf_dataframes( simplecsv_inputs_dir,
                                                         PATH_TO_DEFAULT_CHARGING_MODELS,
                                                         st.session_state.pageCDM_session_state["dict_with_uf_dataframes"] )
    copy_inputs_files_into_cdm_inputs_dir_folder_structure( simplecsv_inputs_dir, cdm_inputs_dir )
    if( "ready_for_simulation" in st.session_state.pageCDM_session_state ):
        del st.session_state.pageCDM_session_state["ready_for_simulation"]
    if( "simulation_completed" in st.session_state.pageCDM_session_state ):
        del st.session_state.pageCDM_session_state["simulation_completed"]  
    #########################
    #########################
    
if( val_to_modify_selection == sel0 ):
    ## We don't do anything for this one. The user must select an option.
    pass

elif( val_to_modify_selection == sel1 ):
    ##################################
    ## Vehicle-Type Characteristics ##
    ##################################
    vehicle_types_list = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][EV_TYPES_VTWO_BASE_NAME]["vehicle_type"].to_list()
    vehtype_to_batsizekWh_map = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][EV_TYPES_VTWO_BASE_NAME].set_index("vehicle_type")["battery_size_kWh"].to_dict()
    vehtype_to_efficiencymilesperkwh_map = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][EV_TYPES_VTWO_BASE_NAME].set_index("vehicle_type")["efficiency_miles_per_kWh"].to_dict()
    select_value_entry = "-- Select Vehicle Type --"
    vehicle_types_list.insert(0,select_value_entry)
    vehicle_type_selection = st.selectbox(
        "Select Vehicle Type to Modify:",
        vehicle_types_list,
        index=0  # default index
    )
    if( vehicle_type_selection == select_value_entry ):
        pass
    else:
        selected_vehtype_current_value_of_bat_size_kWh = float(vehtype_to_batsizekWh_map[vehicle_type_selection])
        selected_vehtype_current_value_of_efficiency_miles_per_kWh = float(vehtype_to_efficiencymilesperkwh_map[vehicle_type_selection])
        
        BAT_SIZE_SELECTION = "Battery Size (kWh)"
        MILES_PER_KWH_SELECTION = "Efficiency (Miles per kWh)"
        characteristics_to_modify_list = [BAT_SIZE_SELECTION, MILES_PER_KWH_SELECTION]
        select_value_entry = "-- Select Vehicle Characteristic --"
        characteristics_to_modify_list.insert(0,select_value_entry)
        vehicle_type_characteristic_selection = st.selectbox(
            "Select Vehicle Characteristic to Modify:",
            characteristics_to_modify_list,
            index=0  # default index
        )
        if( vehicle_type_characteristic_selection == select_value_entry ):
            pass
        else:
            tmpdf = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][EV_TYPES_VTWO_BASE_NAME]
            vehtypeentry_to_rowindex_map = pd.Series(tmpdf.index, index=tmpdf["vehicle_type"]).to_dict()
            rowindex = vehtypeentry_to_rowindex_map[vehicle_type_selection]
            
            if( vehicle_type_characteristic_selection == BAT_SIZE_SELECTION ):
                new_battery_capacity_kWh = st.number_input(
                    "Enter new battery size (kWh)",
                    min_value=0.0,
                    max_value=1250.0,
                    value=selected_vehtype_current_value_of_bat_size_kWh,
                    step=0.1,
                    format="%.1f"
                )
                if st.button("Set new battery size (kWh)"):
                    
                    st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][EV_TYPES_VTWO_BASE_NAME].at[rowindex, "battery_size_kWh"] = new_battery_capacity_kWh
                    reprocess_inputs_after_inputs_adjustment()
                    st.session_state.pageCDM_session_state["new_battery_size_button_just_pressed"] = True
                    st.rerun()
                if( "new_battery_size_button_just_pressed" in st.session_state.pageCDM_session_state and st.session_state.pageCDM_session_state["new_battery_size_button_just_pressed"] == True ):
                    st.success( "Value updated." )
                    del st.session_state.pageCDM_session_state["new_battery_size_button_just_pressed"]
                
            elif( vehicle_type_characteristic_selection == MILES_PER_KWH_SELECTION ):
                new_efficiency_miles_per_kWh = st.number_input(
                    "Enter new efficiency (miles per kWh)",
                    min_value=0.0,
                    max_value=1000.0,
                    value=selected_vehtype_current_value_of_efficiency_miles_per_kWh,
                    step=0.001,
                    format="%.3f"
                )
                if st.button("Set new efficiency (miles per kWh)"):
                    st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][EV_TYPES_VTWO_BASE_NAME].at[rowindex, "efficiency_miles_per_kWh"] = new_efficiency_miles_per_kWh
                    reprocess_inputs_after_inputs_adjustment()
                    st.session_state.pageCDM_session_state["new_efficiency_milesperkWh_button_just_pressed"] = True
                    st.rerun()
                if( "new_efficiency_milesperkWh_button_just_pressed" in st.session_state.pageCDM_session_state and st.session_state.pageCDM_session_state["new_efficiency_milesperkWh_button_just_pressed"] == True ):
                    st.success( "Value updated." )
                    del st.session_state.pageCDM_session_state["new_efficiency_milesperkWh_button_just_pressed"]
        
        
        

elif( val_to_modify_selection == sel2 ):
    #####################################
    ## Vehicle Initial State-of-Charge ##
    #####################################
    vehicle_ids_list = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][FLEET_VEHICLES_BASE_NAME]["vehicle_id"].to_list()
    vehicle_id_to_startSOC_map = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][FLEET_VEHICLES_BASE_NAME].set_index("vehicle_id")["start_SOC_percent"].to_dict()
    select_value_entry = "-- Select Vehicle Id --"
    vehicle_ids_list.insert(0,select_value_entry)
    vehicle_id_selection = st.selectbox(
        "Select Vehicle to Modify:",
        vehicle_ids_list,
        index=0  # default index
    )
    if( vehicle_id_selection != select_value_entry ):
        selected_startSOC = float(vehicle_id_to_startSOC_map[vehicle_id_selection])
    else:
        selected_startSOC = float(0.0)
    new_startSOC = st.number_input("Enter new start SOC (%)", min_value=0.0, max_value=100.0, value=selected_startSOC, step=0.1, format="%.1f")
    if( vehicle_id_selection == select_value_entry ):
        pass
    else:
        if st.button("Set new start SOC"):
            tmpdf = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][FLEET_VEHICLES_BASE_NAME]
            vehid_to_rowindex_map = pd.Series(tmpdf.index, index=tmpdf["vehicle_id"]).to_dict()
            rowindex = vehid_to_rowindex_map[vehicle_id_selection]
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][FLEET_VEHICLES_BASE_NAME].at[rowindex, "start_SOC_percent"] = new_startSOC
            reprocess_inputs_after_inputs_adjustment()
            st.session_state.pageCDM_session_state["new_startSOC_button_just_pressed"] = True
            st.rerun()
        if( "new_startSOC_button_just_pressed" in st.session_state.pageCDM_session_state and st.session_state.pageCDM_session_state["new_startSOC_button_just_pressed"] == True ):
            st.success( "Value updated." )
            del st.session_state.pageCDM_session_state["new_startSOC_button_just_pressed"]
    
elif( val_to_modify_selection == sel3 ):
    ###################################
    ## Vehicle-type of Fleet Vehicle ##
    ###################################
    vehicle_ids_list = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][FLEET_VEHICLES_BASE_NAME]["vehicle_id"].to_list()
    vehicle_id_to_EVType_map = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][FLEET_VEHICLES_BASE_NAME].set_index("vehicle_id")["vehicle_type"].to_dict()
    select_value_entry = "-- Select Vehicle Id --"
    vehicle_ids_list.insert(0,select_value_entry)
    vehicle_id_selection = st.selectbox(
        "Select Vehicle to Modify:",
        vehicle_ids_list,
        index=0  # default index
    )
    evtype_no_selection_entry = "-"
    if( vehicle_id_selection != select_value_entry ):
        selected_EVtype = vehicle_id_to_EVType_map[vehicle_id_selection]
    else:
        selected_EVtype = evtype_no_selection_entry
    if( vehicle_id_selection == select_value_entry ):
        pass
    else:
        EVtypes_list = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][EV_TYPES_VTWO_BASE_NAME]["vehicle_type"].to_list()
        EVtypes_list.insert(0,evtype_no_selection_entry)
        new_EVtype_selection = st.selectbox(
            "Select Vehicle to Modify:",
            EVtypes_list,
            index=EVtypes_list.index(selected_EVtype)
        )
        if( new_EVtype_selection != evtype_no_selection_entry ):
            if st.button("Set new vehicle type"):
                tmpdf = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][FLEET_VEHICLES_BASE_NAME]
                vehid_to_rowindex_map = pd.Series(tmpdf.index, index=tmpdf["vehicle_id"]).to_dict()
                rowindex = vehid_to_rowindex_map[vehicle_id_selection]
                st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][FLEET_VEHICLES_BASE_NAME].at[rowindex, "vehicle_type"] = new_EVtype_selection
                reprocess_inputs_after_inputs_adjustment()
                st.session_state.pageCDM_session_state["set_new_evtype_button_just_pressed"] = True
                st.rerun()
            if( "set_new_evtype_button_just_pressed" in st.session_state.pageCDM_session_state and st.session_state.pageCDM_session_state["set_new_evtype_button_just_pressed"] == True ):
                st.success( "Value updated." )
                del st.session_state.pageCDM_session_state["set_new_evtype_button_just_pressed"]

elif( val_to_modify_selection == sel4 ):
    ########################################
    ## Station EVSE Types and Port Counts ##
    ########################################
    
    ## --helper function--
    def convert_keys_in_dict_to_int( olddict ):
        newdict = dict()
        for oldkey in olddict:
            newdict[ int(oldkey) ] = olddict[oldkey]
        return newdict
    ## --helper function--
    def convert_values_in_list_to_int( oldlist ):
        return [int(x) for x in oldlist]
        
    tmpdf_locs = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][LOCATIONS_BASE_NAME]
    location_ids_list = convert_values_in_list_to_int( tmpdf_locs["location_id"].to_list() )
    locid_to_shortname_map = convert_keys_in_dict_to_int( tmpdf_locs.set_index("location_id")["short_description"].to_dict() )
    locid_to_longname_map = convert_keys_in_dict_to_int( tmpdf_locs.set_index("location_id")["long_description"].to_dict() )
    location_ids_with_name_list = []
    for loc_id in location_ids_list:
        location_ids_with_name_list.append( str(loc_id)+"  ("+locid_to_shortname_map[loc_id]+")" )
    select_value_entry = "-- Select Location Id --"
    location_ids_with_name_list.insert(0,select_value_entry)
    location_id_selection_longstring = st.selectbox(
        "Select Location to Modify:",
        location_ids_with_name_list,
        index=0  # default index
    )
    if( location_id_selection_longstring == select_value_entry ):
        pass
    else:
        location_id_selection = int( location_id_selection_longstring.split(" ")[0] )
        
        all_evse_types_list = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][CHARGER_TYPES_BASE_NAME]["EVSE_type"].to_list()
            
        ## Public
        public_evsetype_to_count_map = dict()
        public_evsetype_to_new_count_map = dict()
        for evse_type in all_evse_types_list:
            tmpdf_public = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME]
            tmpdf_public = tmpdf_public[ tmpdf_public["location_id"].astype(str) == str(location_id_selection) ]
            tmpdf_public = tmpdf_public[ tmpdf_public["EVSE_type"] == evse_type ]
            if( len(tmpdf_public) > 0 ):
                public_evsetype_to_count_map[evse_type] = int(tmpdf_public.set_index("EVSE_type")["number_of_ports"].to_dict()[evse_type])
            else:
                public_evsetype_to_count_map[evse_type] = 0
            public_evsetype_to_new_count_map[evse_type] = public_evsetype_to_count_map[evse_type]
        
        ## Private
        private_evsetype_to_count_map = dict()
        private_evsetype_to_new_count_map = dict()
        for evse_type in all_evse_types_list:
            tmpdf_private = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME]
            tmpdf_private = tmpdf_private[ tmpdf_private["location_id"].astype(str) == str(location_id_selection) ]
            tmpdf_private = tmpdf_private[ tmpdf_private["EVSE_type"] == evse_type ]
            if( len(tmpdf_private) > 0 ):
                private_evsetype_to_count_map[evse_type] = int(tmpdf_private.set_index("EVSE_type")["number_of_ports"].to_dict()[evse_type])
            else:
                private_evsetype_to_count_map[evse_type] = 0
            private_evsetype_to_new_count_map[evse_type] = private_evsetype_to_count_map[evse_type]
        
        
        st.subheader("Selected location Id: "+str(location_id_selection)+"  ("+locid_to_shortname_map[location_id_selection]+"):  "+locid_to_longname_map[location_id_selection])
        st.text( "Public mid-route charging only allows the vehicle to be plugged-in to the charger for the " \
                 "duration required to charge sufficiently to continue on the trip.  Private dwell-charging allows " \
                 "the vehicle to be plugged-in to the charger for the duration of the dwell event, leaving room for " \
                 "smart-charge management (SCM) strategies to be utilized.")
        
        public_evse_col, _, private_evse_col, _  = st.columns((2, 1, 2, 1))
        with public_evse_col:
            st.markdown("**Public Mid-Route Charging:**")
            st.text("Select the desired number of ports for each charger type.")
            for evse_type in all_evse_types_list:
                #st.text("EVSE_type: "+str(evse_type)+"   port count: "+str(public_evsetype_to_count_map[evse_type]))
                public_evsetype_to_new_count_map[evse_type] = st.number_input(
                    label=evse_type,
                    min_value=0,
                    max_value=999,
                    value=public_evsetype_to_count_map[evse_type],
                    step=1,
                    key="public_"+str(location_id_selection)+"_"+evse_type
                )
        
        with private_evse_col:
            st.markdown("**Private Dwell Charging:**")
            st.text("Select the desired number of ports for each charger type.")
            for evse_type in all_evse_types_list:
                #st.text("EVSE_type: "+str(evse_type)+"   port count: "+str(private_evsetype_to_count_map[evse_type]))
                private_evsetype_to_new_count_map[evse_type] = st.number_input(
                    label=evse_type,
                    min_value=0,
                    max_value=999,
                    value=private_evsetype_to_count_map[evse_type],
                    step=1,
                    key="private_"+str(location_id_selection)+"_"+evse_type
                )
        
        # --- on button click function ---
        def station_design_on_button_click():
            tmpdf_public = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME]
            public_locid_evse_pair_to_rowindex_map = dict()
            
            tmpdf_private = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME]
            private_locid_evse_pair_to_rowindex_map = dict()
            
            # Public
            for rowindex in range(0,len(tmpdf_public)):
                row = tmpdf_public.iloc[[rowindex]]
                loc_id = int(row["location_id"].item())
                evse_type = str(row["EVSE_type"].item())
                public_locid_evse_pair_to_rowindex_map[ (loc_id,evse_type) ] = rowindex
            
            # Private
            for rowindex in range(0,len(tmpdf_private)):
                row = tmpdf_private.iloc[[rowindex]]
                loc_id = int(row["location_id"].item())
                evse_type = str(row["EVSE_type"].item())
                private_locid_evse_pair_to_rowindex_map[ (loc_id,evse_type) ] = rowindex
            
            for evse_type in all_evse_types_list:
                locidevsepair_key = (int(location_id_selection),str(evse_type))
                
                # Public
                public_new_num_ports = public_evsetype_to_new_count_map[evse_type]
                if( locidevsepair_key in public_locid_evse_pair_to_rowindex_map ):
                    rowindex = public_locid_evse_pair_to_rowindex_map[locidevsepair_key]
                    st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME].at[rowindex, "number_of_ports"] = public_new_num_ports
                else:
                    ## Add a row to the dataframe:
                    if( public_new_num_ports > 0 ):
                        curr_len = len( st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME] )
                        st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME].loc[curr_len] = {
                            "location_id": location_id_selection,
                            "EVSE_type": evse_type,
                            "number_of_ports": public_new_num_ports
                        }
                
                # Private
                private_new_num_ports = private_evsetype_to_new_count_map[evse_type]
                if( locidevsepair_key in private_locid_evse_pair_to_rowindex_map ):
                    rowindex = private_locid_evse_pair_to_rowindex_map[locidevsepair_key]
                    st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME].at[rowindex, "number_of_ports"] = private_new_num_ports
                else:
                    ## Add a row to the dataframe:
                    if( private_new_num_ports > 0 ):
                        curr_len = len( st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME] )
                        st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME].loc[curr_len] = {
                            "location_id": location_id_selection,
                            "EVSE_type": evse_type,
                            "number_of_ports": private_new_num_ports
                        }
            
            ######################################################
            ##  Drop indices of rows with zero ports, and sort. ##
            ######################################################
            tmpdf_public = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME]
            tmpdf_private = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME]
            public_indices_of_rows_to_remove = []
            private_indices_of_rows_to_remove = []
            # Public
            for rowindex in range(0,len(tmpdf_public)):
                row = tmpdf_public.iloc[[rowindex]]
                n_ports = row["number_of_ports"].item()
                if( n_ports <= 0 ):
                    public_indices_of_rows_to_remove.append(rowindex)
            # Private
            for rowindex in range(0,len(tmpdf_private)):
                row = tmpdf_private.iloc[[rowindex]]
                n_ports = row["number_of_ports"].item()
                if( n_ports <= 0 ):
                    private_indices_of_rows_to_remove.append(rowindex)
            
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME].drop(index=public_indices_of_rows_to_remove, inplace=True)
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME].sort_values(by=["location_id","EVSE_type"], inplace=True)
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME].reset_index(drop=True, inplace=True)  ## <--- This is to make sure the row indices are still in original order 0,1,2,3... etc. 
            
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME].drop(index=private_indices_of_rows_to_remove, inplace=True)
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME].sort_values(by=["location_id","EVSE_type"], inplace=True)
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME].reset_index(drop=True, inplace=True)    ## <--- This is to make sure the row indices are still in original order 0,1,2,3... etc. 
        
            # Process everything and then we're done.
            reprocess_inputs_after_inputs_adjustment()
            st.session_state.pageCDM_session_state["adjust_evse_port_counts_button_just_pressed"] = True
        
        if st.button("Set new station design at location id "+str(location_id_selection)+" ("+locid_to_shortname_map[location_id_selection]+")",
                     on_click=station_design_on_button_click,
                     key="station_design_button_for_locid"+str(location_id_selection) ):
            st.rerun()
        if( "adjust_evse_port_counts_button_just_pressed" in st.session_state.pageCDM_session_state and st.session_state.pageCDM_session_state["adjust_evse_port_counts_button_just_pressed"] == True ):
            st.success( "Value updated." )
            del st.session_state.pageCDM_session_state["adjust_evse_port_counts_button_just_pressed"]



else:
    pass






#############################
#############################
#############################
## OSRM MAP FILE SELECTION ##
#############################
#############################
#############################

with st.sidebar:

    ####################################################################
    # Look at all the possible base-names in the maps directory        #
    # and put these as options into a drop-down for the user to select #
    ####################################################################

    st.subheader("Choose an OSRM map that includes the region covered by the routes (used during simulation).")

    ## Loading all the map options from the maps folder and put here.
    map_options_set, full_path_map_options_set = generate_user_available_maps_set( st.session_state.maps_dir )
    #map_options = ["us-south-latest.osrm", "hello.osrm", "starwars.osrm"]
    map_options = list(map_options_set)
    map_options.sort()

    ## Look up what the user selected last time, if we're coming back.
    if( "default_osrm_map_index" in st.session_state.pageCDM_session_state ):
        default_osrm_map_index = st.session_state.pageCDM_session_state["default_osrm_map_index"]
        if( default_osrm_map_index < 0 or default_osrm_map_index >= len(map_options) ):
            default_osrm_map_index = 0
    else:
        default_osrm_map_index = 0

    ## Making a selection box for the user to select the map option.
    maps_osrm_name = st.selectbox(
        "Select OSRM map data:",
        map_options,
        index=default_osrm_map_index  # default index
    )
    
    # Store what the user selected so it stays the same when we come back.
    if( maps_osrm_name in map_options ):
        st.session_state.pageCDM_session_state["default_osrm_map_index"] = map_options.index(maps_osrm_name)
    else:
        st.session_state.pageCDM_session_state["default_osrm_map_index"] = 0
    
    mcol1, mcol2 = st.columns((1,1), gap="small")
    with mcol1:
        if st.button("Select Map"):
            st.session_state.pageCDM_session_state["maps_osrm_name"] = maps_osrm_name
    with mcol2:
        if st.button("Add new map to list...", key="link_to_osrm_map_load"):
            osrm_workflow = st.session_state.workflows_dict["osrm_map_load"]
            st.session_state["selected_workflow"] = osrm_workflow["key"]
            st.switch_page(osrm_workflow["target_page"])

if "maps_osrm_name" not in st.session_state.pageCDM_session_state:
    st.stop()

st.session_state.pageCDM_session_state["maps_osrm_name"] = maps_osrm_name
    
with st.sidebar:    
    st.success( "Map selected: "+str(st.session_state.pageCDM_session_state["maps_osrm_name"]) )
    st.write("Map selected:", maps_osrm_name)




#############################
#############################
#############################
##    Timestep Selection   ##
#############################
#############################
#############################

with st.sidebar:

    st.subheader("Select a simulation timestep")

    ## Making a selection box for the user to select the timestep
    timestep_options = [
        "10 seconds",
        "30 seconds",
        "1 minute"
    ]
    timestep_str_selection = st.selectbox(
        "Simulation time step:",
        timestep_options,
        index=1  # default index
    )
    def convert_timestep_str_to_float( ts_str ):
        if( ts_str == "10 seconds" ):
            return 10.0
        elif( ts_str == "30 seconds" ):
            return 30.0
        elif( ts_str == "1 minute" ):
            return 60.0
        elif( ts_str == "5 minutes" ):
            return 300.0
        else:
            return 30.0
    if st.button("Select Timestep"):
        timestep_selection_sec = convert_timestep_str_to_float( timestep_str_selection )
        st.session_state.pageCDM_session_state["timestep_selection_sec"] = timestep_selection_sec
        reprocess_inputs_after_inputs_adjustment()

if "timestep_selection_sec" not in st.session_state.pageCDM_session_state:
    st.stop()




#############################
#############################
#############################
##  Sim Length (num days)  ##
#############################
#############################
#############################

with st.sidebar:

    st.subheader("Select a simulation length (in days)")

    simulation_length_days = int(st.number_input(
        "Simulation length (number of days)",
        min_value=1,
        value=approx_sim_n_days,
        step=1
    ))

    if st.button("Verify selection of simulation length (number of days)"):
        st.session_state.pageCDM_session_state["cdm_simulation_length_days_selection"] = simulation_length_days
        reprocess_inputs_after_inputs_adjustment()

if "cdm_simulation_length_days_selection" not in st.session_state.pageCDM_session_state:
    st.stop()







##########################################
##########################################
##########################################
##   Getting ready to start simulation  ##
##########################################
##########################################
##########################################

######
## Finish auto-generating the remainder of the input files.
######

timestep_selection_sec = st.session_state.pageCDM_session_state["timestep_selection_sec"]

# Load details about each EVSE_type
evsetypes_to_level_map = load_EVSE_types_and_levels( cdm_inputs_dir )

# Load details about each EV_type
evtype_to_batterysizekWh_map, evtype_to_whpermile_map = load_EV_types_and_data( cdm_inputs_dir )

# Generate the global.json
create_global_json_file( cdm_inputs_dir, ce_class_names_list, timestep_selection_sec, evsetypes_to_level_map )

# Generate the CBM files.
create_CBM_files( cdm_inputs_dir )

# Generate the CE_class files
create_CE_class_inputs_json_files( cdm_inputs_dir,
                                   ce_class_names_list,    #  ce_class_names_list,
                                   ce_class_to_id_map,     #  ce_class_to_id_map,
                                   ce_class_to_evtype_map, #  ce_class_to_evtype_map,
                                   evtype_to_batterysizekWh_map, #  evtype_to_batterysizekWh_map,
                                   evtype_to_whpermile_map,      #  evtype_to_whpermile_map
                                   evsetypes_to_level_map        #  evsetypes_to_level_map
                                )

# Generate the costs files
create_costs_files( cdm_inputs_dir, evsetypes_to_level_map )

# Generate the station usage files
create_station_usage_files( cdm_inputs_dir, station_ids_array, ce_class_to_id_map, evsetypes_to_level_map )

# # Show extracted file structure
# st.subheader("Uploaded files")
# for path in Path(workspace_temp_dir).rglob("*"):
#     st.text(path.relative_to(workspace_temp_dir))
# st.title("Above are the files!")

with st.sidebar:

    st.subheader("The simulation is ready to run. Press the button below to continue.")
    if st.button("Start simulation"):
        st.session_state.pageCDM_session_state["ready_for_simulation"] = True

if "ready_for_simulation" not in st.session_state.pageCDM_session_state:
    st.stop()






###############################################
###############################################
###############################################
###############################################
#  Run the Caldera_CDM agent-itins simulation #
###############################################
###############################################
###############################################
###############################################

if( "simulation_completed" not in st.session_state.pageCDM_session_state or \
    st.session_state.pageCDM_session_state["simulation_completed"] == False ):
    run_CDM_test_run( str(cdm_inputs_dir),
                      str(cdm_outputs_dir),
                      str(charging_models_dir),
                      str(st.session_state.maps_dir),
                      maps_osrm_name,
                      simulation_length_days,
                      "private_stations.csv" )

# Process output files to prepare for ICM.
process_CDM_outputs_to_prepare_for_ICM( cdm_inputs_dir, cdm_outputs_dir, foricm_outputs_dir )

# Loop over the new files in the outputs dir to add them to 
# st.session_state.pageCDM_session_state["user_working_files_set"]
for fnam in os.listdir(cdm_outputs_dir):
    full_path = os.path.join(cdm_outputs_dir, fnam)
    st.session_state.pageCDM_session_state["user_working_files_set"].add(full_path)

# Loop over the new files in the outputs dir to add them to 
# st.session_state.pageCDM_session_state["user_working_files_set"]
for fnam in os.listdir(foricm_outputs_dir):
    full_path = os.path.join(foricm_outputs_dir, fnam)
    st.session_state.pageCDM_session_state["user_working_files_set"].add(full_path)

with st.sidebar:
    st.success("Simulation completed. See the main page for results. (You may need to scroll down).")
st.session_state.pageCDM_session_state["simulation_completed"] = True





##############################
##############################
##############################
##############################
## Build a plotly bar-chart ##
##############################
##############################
##############################
##############################

st.title("Results")

# Reading in a csv file to a dataframe.
aedf = pd.read_csv( os.path.join( cdm_outputs_dir, "agents_end_of_sim_data.csv" ), keep_default_na = False, index_col = False )

# Select a maximum number of items to plot.
max_index = len(aedf)
# if( max_index > 50 ):
#     max_index = 50

## Get the data
vehicles = aedf["itinerary_name"].tolist()[0:max_index]
soc_values = (aedf["SOC"].to_numpy()*100.0)[0:max_index]
status = aedf["status"].tolist()[0:max_index]
truncated_status = []
for s in status:
    truncated_status.append( s[12:] )

# --- Build the chart ---
fig = go.Figure()

BAR_HEIGHT = 10   # pixels per vehicle — increase for chunkier bars
MIN_HEIGHT = 600  # floor so the chart never looks empty
fig_height = max(MIN_HEIGHT, BAR_HEIGHT * len(vehicles))
actual_approx_bar_height = fig_height / len(vehicles)

fig.add_trace(go.Bar(
    x=soc_values,
    y=vehicles,
    orientation="h",
    marker=dict(
        color=soc_values,
        colorscale="RdYlGn",   # Red → Yellow → Green by SOC level
        cmin=0,
        cmax=100,
        colorbar=dict(
            title="SOC (%)",
            lenmode="pixels",
            len=0.8*fig_height,
            yanchor="middle",
            y=0.5,
        )
    ),
    text=[f"{v:.1f}%" for v in soc_values],
    textposition="outside",
))

# Add vehicle name labels at the left edge of each bar
fig.add_trace(go.Scatter(
    x=[0] * len(vehicles),   # pin to x=0 (left edge)
    y=vehicles,
    mode="text",
    text=truncated_status,
    textposition="middle right",  # just inside the left edge
    textfont=dict(color="black", size=min(20,actual_approx_bar_height) ),
    showlegend=False,
    hoverinfo="skip",
))

fig.update_layout(
    title="EV Fleet – State of Charge At End Of Simulation",
    yaxis_title="Vehicle",
    xaxis=dict(
        title="SOC (%)",
        range=[0, 110],  # extra headroom for outside labels
        ticksuffix="%",
    ),
    plot_bgcolor="white",
    bargap=0.3,
)

st.plotly_chart(fig, width='stretch', height=fig_height)




############################################
## Load data from SOC-history output file ##
############################################

# Reading in a csv file to a dataframe.
## CE_class_id,CE_class_name,itinerary_name,time_sec,distance_miles,soc
sochdf = pd.read_csv( os.path.join( cdm_outputs_dir, "agents_SOC_history_data.csv" ), keep_default_na = False, index_col = False )
## Collect each itinerary_name into it's own dataframe and make a list.
each_itinerary_df_list = []
set_of_all_CE_class_ids = set(sochdf["CE_class_id"].unique())
for seclassid in set_of_all_CE_class_ids:
    filtered_1_sochdf = sochdf[sochdf["CE_class_id"] == seclassid]
    set_of_all_itinerary_names = set(filtered_1_sochdf["itinerary_name"].unique())
    for itinerary_name in set_of_all_itinerary_names:
        filtered_2_sochdf = filtered_1_sochdf[filtered_1_sochdf["itinerary_name"] == itinerary_name]
        each_itinerary_df_list.append( (str(itinerary_name),filtered_2_sochdf) )

################################
## Build a plotly SOC-vs-time ##
################################

_, middlecol, _ = st.columns((1, 2, 1))
with middlecol:
    xaxis_unit_selection = st.selectbox(
        "Time unit selection:",
        ["Seconds","Minutes","Hours","Days"],
        index=3  # default index
    )

fig = go.Figure()
min_x = 99999999.0
max_x = -99999999.0
for i, (itinerary_name,df) in enumerate(each_itinerary_df_list):
    xvec_secs = df["time_sec"].to_numpy()
    xvec_minutes = xvec_secs / 60.0
    xvec_hours = xvec_secs / 3600.0
    xvec_days = xvec_hours / 24.0
    xtimelabel_secs = "Time (sec)"
    xtimelabel_minutes = "Time (min)"
    xtimelabel_hours = "Time (hrs)"
    xtimelabel_days = "Time (days)"
    if( xaxis_unit_selection == "Seconds" ):
        xvec = xvec_secs
        xtimelabel = xtimelabel_secs
    elif( xaxis_unit_selection == "Minutes" ):
        xvec = xvec_minutes
        xtimelabel = xtimelabel_minutes
    elif( xaxis_unit_selection == "Hours" ):
        xvec = xvec_hours
        xtimelabel = xtimelabel_hours
    elif( xaxis_unit_selection == "Days" ):
        xvec = xvec_days
        xtimelabel = xtimelabel_days
    else:
        xvec = xvec_secs
        xtimelabel = xtimelabel_secs
    yvec = 100.0*df["soc"].to_numpy()
    fig.add_trace(go.Scatter(
        x=xvec,
        y=yvec,
        mode="lines",
        name="Vehicle: "+str(itinerary_name)
    ))
    if( xvec.min() < min_x ):
        min_x = xvec.min()
    if( xvec.max() > max_x ):
        max_x = xvec.max()
fig.update_layout(
    title="SOC vs Time",
    xaxis=dict(
        title=xtimelabel,
        range=[min_x, max_x], 
        ticksuffix="",
    ),
    yaxis=dict(
        title="SOC (%)",
        range=[0, 100],
        tickmode="linear",
        tick0=0,
        dtick=10,
        ticksuffix="%",
    ),
    showlegend=True,
    legend=dict(
        y=1,
        yanchor="top",
        x=1.02,
        xanchor="left",
        traceorder="normal",
        itemsizing="constant"
    )
)
st.plotly_chart(fig)

####################################
## Build a plotly SOC-vs-distance ##
####################################

fig = go.Figure()

min_x = 99999999.0
max_x = -99999999.0
for i, (itinerary_name,df) in enumerate(each_itinerary_df_list):
    xvec = df["distance_miles"].to_numpy()
    yvec = 100.0*df["soc"].to_numpy()
    fig.add_trace(go.Scatter(
        x=xvec,
        y=yvec,
        mode="lines",
        name="Vehicle: "+str(itinerary_name)
    ))
    if( xvec.min() < min_x ):
        min_x = xvec.min()
    if( xvec.max() > max_x ):
        max_x = xvec.max()
fig.update_layout(
    title="SOC vs Distance (miles)",
    xaxis=dict(
        title="Distance (miles)",
        range=[min_x, max_x], 
        ticksuffix="",
    ),
    yaxis=dict(
        title="SOC (%)",
        range=[0, 100],
        tickmode="linear",
        tick0=0,
        dtick=10,
        ticksuffix="%",
    ),
    showlegend=True,
    legend=dict(
        y=1,
        yanchor="top",
        x=1.02,
        xanchor="left",
        traceorder="normal",
        itemsizing="constant"
    )
)
st.plotly_chart(fig)



endbuttons_col_01, endbuttons_col_02, endbuttons_col_03 = st.columns((1,1,1))

with endbuttons_col_01:
    ##########################
    ### Link to to to home ###
    ##########################
    try:
        st.page_link(
            "home.py",
            label="Home",
            icon=":material/home:",
        )
    except Exception:
        st.caption("Home navigation is available when this workflow is opened from the main app [2].")

with endbuttons_col_02:
    ############################
    ### button to start over ###
    ############################
    if( st.button("🔄 Start Over", on_click=start_over, key="start_over_02") ):
        st.rerun()

with endbuttons_col_03:
    ###################################
    ### button to run ICM analysis  ###
    ###################################
    if( st.button("Run Power Profile and Cost Analysis", key="do_pp_and_cost_analysis_01") ):
        # Set the 'pageICM_session_state' to the state where we've already selected to load simulation results.
        st.session_state.pageICM_session_state["ICM_input_files_source_mode"] = "USER_FILES"
        icm_workflow = st.session_state.workflows_dict["icm_analysis"]
        st.session_state["selected_workflow"] = icm_workflow["key"]
        st.switch_page(icm_workflow["target_page"])













