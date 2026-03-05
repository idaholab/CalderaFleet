import streamlit as st
from pathlib import Path
import uuid
import pandas as pd
import tempfile
import os
import zipfile
import json
import shutil
import re
import subprocess
#from icm import run_icm_sim
from ui_helpers import (
    ensure_run_dir,
    inject_button_styles,
    load_csv,
    render_logo,
    show_optional_dataframe,
    upload_csv_section,
)
from cdm_helper import (
    run_CDM_test_run
)

SCRIPT_DIR = Path(__file__).resolve().parent
LOGO_PATH = SCRIPT_DIR.parent / "assets" / "CALDERACDM_Logo_Horz.jpg"
GENERAL_CBM_PATH = SCRIPT_DIR.parent / "general_CBM"

st.set_page_config(
    page_title="CalderaFleet",
    page_icon=LOGO_PATH,
    layout="wide",
)

inject_button_styles()
render_logo(LOGO_PATH)


# st.text("------------")
# st.text("st.session_state keys right now, at the top of the script:")
# session_state_keys = list(st.session_state.keys())
# session_state_keys.sort()
# for key in session_state_keys:
#     st.text(key)
# st.text("------------")



# 1) Initialize your "route" once
if "start_mode" not in st.session_state:
    st.session_state.start_mode = "START"
if "page" not in st.session_state:
    st.session_state.page = "start"
if "file_uploader_dict" not in st.session_state:
    st.session_state.file_uploader_dict = dict()
if "user_working_files_set" not in st.session_state:
    st.session_state.user_working_files_set = set()


#################################################################
# Create the CDM workspace temporary directory ONCE per session #
#################################################################
if "cdm_workspace_temp_dir" not in st.session_state:
    st.session_state.cdm_workspace_temp_dir_obj = tempfile.TemporaryDirectory()
    st.session_state.cdm_workspace_temp_dir = st.session_state.cdm_workspace_temp_dir_obj.name
cdm_workspace_temp_dir = st.session_state.cdm_workspace_temp_dir

st.write("Data Uploaded to : {}".format(cdm_workspace_temp_dir))


##############################################
# Determine the pre-mounted maps data folder #
# (either mounted in the docker container or #
# located one level up from the CalderaFleet #
# directory when in development mode)        #
##############################################

maps_dir_option_1 = "./mounted_maps_data_directory"
maps_dir_option_2 = "../agent_itins_shared_read_only_data/map_data/vaMapCH"
if os.path.isdir( maps_dir_option_1 ):
    maps_dir = maps_dir_option_1
elif os.path.isdir( maps_dir_option_2 ):
    maps_dir = maps_dir_option_2
else:
    maps_dir = maps_dir_option_1
    print("ERROR: Maps dir not found.")









######
######
######
######
######
######
def back_to_start_of_app():
    keys_that_persist = set([
        "user_working_files_set",
        "cdm_workspace_temp_dir",
        "cdm_workspace_temp_dir_obj"
    ])
    for key in list(st.session_state.keys()):
        if( not (key in keys_that_persist) ):
            del st.session_state[key]


######
######
######
######
######
######
def do_file_upload( instruction_to_user,
                    name_of_file_to_upload,
                    save_dir,
                    type_file_ext_without_dot ):
    
    file_upload_key = (instruction_to_user,name_of_file_to_upload,save_dir,type_file_ext_without_dot)
    uploaded_file_path = os.path.join(save_dir, name_of_file_to_upload)
    
    st.title("Upload file '"+name_of_file_to_upload+"'")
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
            st.session_state.file_uploader_dict[file_upload_key] = uploaded_file.getvalue()
    
    # If the user successfully uploaded and acknowledged it, then we return true.
    if( file_upload_key in st.session_state.file_uploader_dict ):
        st.session_state.user_working_files_set.add(str(uploaded_file_path))
        return True
    
    # Otherwise we return false.
    return False



#########
##################
###########################
####################################
#    Prespare or Auto-generate the following files:
#          CBM/<ce_class_name>/___all_the_CBM_files____
#          CE_class/<ce_class_name>/CE_class_inputs.json
#          CE_class/<ce_class_name>/energy_vs_time.csv
#          costs/___all_the_costs_files____
#          global.json
#          station_usage/LD_HPC/station_usage_base.csv
#          station_usage/LD_HPC/station_usage_results.json








######
######
######
######
######
######
def load_EVSE_types_and_levels( inputs_dir ):
    evse_df = pd.read_csv(
        os.path.join( inputs_dir, "charging_models", "EVSE_inputs.csv" ),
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
def load_EV_types_and_data( inputs_dir ):
    ev_df = pd.read_csv(
        os.path.join( inputs_dir, "charging_models", "EV_inputs.csv" ),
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
def load_station_ids_array( inputs_dir ):
    stations_df = pd.read_csv(
        os.path.join( inputs_dir, "topology", "station.csv" ),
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
def create_global_json_file( inputs_dir, ce_class_names_list, timestep_selection_sec, evsetype_to_level_map ):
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
    with open( os.path.join( inputs_dir, "global.json" ), 'w') as json_file:
        json.dump(global_json_dict, json_file, indent=4)







######
######
######
######
######
######
# CBM files
def create_CBM_files( inputs_dir ):
    source_dir = GENERAL_CBM_PATH
    destination_dir = os.path.join( inputs_dir, "CBM", "general_CBM" )
    shutil.copytree(source_dir, destination_dir, dirs_exist_ok=True)







######
######
######
######
######
######
# Costs files
def create_costs_files( inputs_dir, evsetypes_to_level_map ):
        ### For now I'm hard-coding these.
        cost_of_time_when_driving_usd_per_min = 1.00
        cost_of_wear_and_tear_usd_per_mile = 0.05
        cost_of_extra_inconvenience_usd_per_min = 0.25
        LB__cost_per_min_usd = 0.05
        LB__cost_per_kWh_usd = 0.10
        LB__connection_cost_usd = 0.00
        UB__cost_per_min_usd = 1.00
        UB__cost_per_kWh_usd = 2.00
        UB__connection_cost_usd = 5.00
        additional_fixed_cost_usd = 1.0
        power_limit_kW = 9000.0
        costs_dir = os.path.join( inputs_dir, "costs" )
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
def create_station_usage_files( inputs_dir, station_ids_array, ce_class_to_id_map, evsetypes_to_level_map ):
    write_to_dir = os.path.join( inputs_dir, "station_usage", "LD_HPC" )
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
def create_CE_class_inputs_json_files( inputs_dir,
                                       ce_class_names_list,
                                       ce_class_to_id_map,
                                       ce_class_to_evtype_map,
                                       evtype_to_batterysizekWh_map,
                                       evtype_to_whpermile_map,
                                       evsetypes_to_level_map ):
    ce_class_dir = os.path.join( inputs_dir, "CE_class" )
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
    pass

####################################
###########################
##################
#########









######
######
######
######
######
######
def generate_CE_class_folders( inputs_dir ):
    
    ## Read in inputs/combined_itineraries/itinerary_move_events_v2.csv
    ##  and then determine the different EV_types that are in there.
    ##  Then, each EV_type becomes its own CE_class.
    ##  Then, we create the appropriate CE_classes folders.
    
    primary_MoveEv_df = pd.read_csv(
        os.path.join( inputs_dir, "combined_itineraries", "itinerary_move_events_v2.csv" ),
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
        out_dir = os.path.join( inputs_dir, "itineraries", ceclassname )
        os.makedirs(out_dir, exist_ok=True)
        out_file_full_path = os.path.join( out_dir, "itinerary_move_events_v2.csv" )
        sub_df.to_csv( out_file_full_path, index=False )
    
    primary_initialSOC_df = pd.read_csv(
        os.path.join( inputs_dir, "combined_itineraries", "itinerary_initial_socs_v2.csv" ),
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
        out_dir = os.path.join( inputs_dir, "itineraries", ceclassname )
        os.makedirs(out_dir, exist_ok=True)
        out_file_full_path = os.path.join( out_dir, "itinerary_initial_socs_v2.csv" )
        sub_df.to_csv( out_file_full_path, index=False )
    
    primary_finalSOC_df = pd.read_csv(
        os.path.join( inputs_dir, "combined_itineraries", "itinerary_target_final_socs_v2.csv" ),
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
        out_dir = os.path.join( inputs_dir, "itineraries", ceclassname )
        os.makedirs(out_dir, exist_ok=True)
        out_file_full_path = os.path.join( out_dir, "itinerary_target_final_socs_v2.csv" )
        sub_df.to_csv( out_file_full_path, index=False )
    
    # Finish making the CE_class directories in the other places they are needed.
    for ceclassname in ce_class_names_list:
        ##### os.makedirs(os.path.join( inputs_dir, "CBM", ceclassname ), exist_ok=True)
        os.makedirs(os.path.join( inputs_dir, "CE_class", ceclassname ), exist_ok=True)
        os.makedirs(os.path.join( inputs_dir, "itin_caches", ceclassname ), exist_ok=True)
    ## Make one more CBM folder that we will use unless we use a unique one.
    os.makedirs(os.path.join( inputs_dir, "CBM", "general_CBM" ), exist_ok=True)

    return ce_class_names_list, ce_class_to_id_map, ce_class_to_evtype_map






######
######
######
######
def generate_user_available_maps_set():
    
    map_options_set = set()
    full_path_map_options_set = set()
    for fnam in os.listdir(maps_dir):
        full_path = os.path.join(maps_dir, fnam)
        if os.path.isfile(full_path):
            print(fnam)
            base1, ext1 = os.path.splitext(fnam)
            base2, ext2 = os.path.splitext(base1)
            if( ext2 == ".osrm" ):
                map_options_set.add(base1)
                full_path_map_options_set.add( os.path.join(maps_dir, base1)+"*" )
    return map_options_set, full_path_map_options_set
    



######
######
######
######
def generate_user_available_osm_pbf_set():
    osmpbf_options_set = set()
    full_path_osmpbf_options_set = set()
    for fnam in os.listdir(maps_dir):
        full_path = os.path.join(maps_dir, fnam)
        ##st.write(full_path)
        if os.path.isfile(full_path):
            if( full_path[-8:] == ".osm.pbf" ):
                osmpbf_options_set.add(fnam)
                full_path_osmpbf_options_set.add( full_path )
    return osmpbf_options_set, full_path_osmpbf_options_set








######
######
######
######
######
######
def do_CDM_sim_with_individual_files_upload():
        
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
    
    inputs_dir = os.path.join( cdm_workspace_temp_dir, "inputs" )
    Path(inputs_dir).mkdir(exist_ok=True)
    outputs_dir_PathObj = ( Path(cdm_workspace_temp_dir) / "outputs" )
    outputs_dir_PathObj.mkdir(exist_ok=True)
    outputs_dir = str(outputs_dir_PathObj)
    charging_models_dir_PathObj = ( Path(inputs_dir) / "charging_models" )
    charging_models_dir_PathObj.mkdir(exist_ok=True)
    charging_models_dir = str(charging_models_dir_PathObj)
    
    file_to_upload = "EV_inputs.csv"
    save_dir = os.path.join( inputs_dir, "charging_models" )
    success = do_file_upload( "Please upload '"+file_to_upload+"'.", file_to_upload, save_dir, "csv" )
    if( success ):
        st.session_state.upfile01 = file_to_upload
    
    if( "upfile01" in st.session_state ):
    
        file_to_upload = "EVSE_inputs.csv"
        save_dir = os.path.join( inputs_dir, "charging_models" )
        success = do_file_upload( "Please upload '"+file_to_upload+"'.", file_to_upload, save_dir, "csv" )
        if( success ):
            st.session_state.upfile02 = file_to_upload
        
        if( "upfile02" in st.session_state ):
        
            file_to_upload = "station.csv"
            save_dir = os.path.join( inputs_dir, "topology" )
            success = do_file_upload( "Please upload '"+file_to_upload+"'.", file_to_upload, save_dir, "csv" )
            if( success ):
                st.session_state.upfile03 = file_to_upload
                station_ids_array = load_station_ids_array( os.path.join( cdm_workspace_temp_dir, "inputs" ) )
            
            if( "upfile03" in st.session_state ):
            
                file_to_upload = "SE.csv"
                save_dir = os.path.join( inputs_dir, "topology" )
                success = do_file_upload( "Please upload '"+file_to_upload+"'.", file_to_upload, save_dir, "csv" )
                if( success ):
                    st.session_state.upfile04 = file_to_upload
                
                if( "upfile04" in st.session_state ):
                
                    file_to_upload = "itinerary_move_events_v2.csv"
                    save_dir = os.path.join( inputs_dir, "combined_itineraries" )
                    success = do_file_upload( "Please upload '"+file_to_upload+"'.", file_to_upload, save_dir, "csv" )
                    if( success ):
                        st.session_state.upfile05 = file_to_upload
                    
                    if( "upfile05" in st.session_state ):
                    
                        file_to_upload = "itinerary_initial_socs_v2.csv"
                        save_dir = os.path.join( inputs_dir, "combined_itineraries" )
                        success = do_file_upload( "Please upload '"+file_to_upload+"'.", file_to_upload, save_dir, "csv" )
                        if( success ):
                            st.session_state.upfile06 = file_to_upload
                        
                        if( "upfile06" in st.session_state ):
                            
                            file_to_upload = "itinerary_target_final_socs_v2.csv"
                            save_dir = os.path.join( inputs_dir, "combined_itineraries" )
                            success = do_file_upload( "Please upload '"+file_to_upload+"'.", file_to_upload, save_dir, "csv" )
                            if( success ):
                                st.session_state.upfile07 = file_to_upload
                            
                            all_files_uploaded = (
                                "upfile01" in st.session_state and \
                                "upfile02" in st.session_state and \
                                "upfile03" in st.session_state and \
                                "upfile04" in st.session_state and \
                                "upfile05" in st.session_state and \
                                "upfile06" in st.session_state and \
                                "upfile07" in st.session_state
                            )
                            if( all_files_uploaded ):
                                
                                # Separate the Move events file (and associated soc files) into
                                # each CE_class, and build the CE_class folders.
                                ce_class_names_list, ce_class_to_id_map, ce_class_to_evtype_map = generate_CE_class_folders( inputs_dir )
                                
                                ## Making a selection box for the user to select the timestep
                                timestep_options = ["10 seconds","30 seconds","1 minute","5 minutes"]
                                timestep_str_selection = st.selectbox(
                                    "Simulation time step:",
                                    timestep_options,
                                    index=0  # default index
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
                                    st.session_state.timestep_selection_sec = timestep_selection_sec
                                
                                if "timestep_selection_sec" in st.session_state:
                                
                                    ######
                                    ## Finish auto-generating the remainder of the input files.
                                    ######
                                    
                                    timestep_selection_sec = st.session_state.timestep_selection_sec
                                
                                    # Load details about each EVSE_type
                                    evsetypes_to_level_map = load_EVSE_types_and_levels( inputs_dir )
                            
                                    # Load details about each EV_type
                                    evtype_to_batterysizekWh_map, evtype_to_whpermile_map = load_EV_types_and_data( inputs_dir )
                                
                                    # Generate the global.json
                                    create_global_json_file( inputs_dir, ce_class_names_list, timestep_selection_sec, evsetypes_to_level_map )
                                
                                    # Generate the CBM files.
                                    create_CBM_files( inputs_dir )
                                    
                                    # Generate the CE_class files
                                    create_CE_class_inputs_json_files( inputs_dir,
                                                                       ce_class_names_list,    #  ce_class_names_list,
                                                                       ce_class_to_id_map,     #  ce_class_to_id_map,
                                                                       ce_class_to_evtype_map, #  ce_class_to_evtype_map,
                                                                       evtype_to_batterysizekWh_map, #  evtype_to_batterysizekWh_map,
                                                                       evtype_to_whpermile_map,      #  evtype_to_whpermile_map
                                                                       evsetypes_to_level_map        #  evsetypes_to_level_map
                                                                    )
                                    
                                    # Generate the costs files
                                    create_costs_files( inputs_dir, evsetypes_to_level_map )
                                    
                                    # Generate the station usage files
                                    create_station_usage_files( inputs_dir, station_ids_array, ce_class_to_id_map, evsetypes_to_level_map )

                                    # # Show extracted file structure
                                    # st.subheader("Uploaded files")
                                    # for path in Path(cdm_workspace_temp_dir).rglob("*"):
                                    #     st.text(path.relative_to(cdm_workspace_temp_dir))
                                    # st.title("Above are the files!")

                                    ####################################################################
                                    # Look at all the possible base-names in the maps directory        #
                                    # and put these as options into a drop-down for the user to select #
                                    ####################################################################
                                    
                                    st.write("Select a map")

                                    ## Loading all the map options from the maps folder and put here.
                                    map_options_set, full_path_map_options_set = generate_user_available_maps_set()
                                    #map_options = ["us-south-latest.osrm", "hello.osrm", "starwars.osrm"]
                                    map_options = list(map_options_set)
                                    
                                    ## Making a selection box for the user to select the map option.
                                    maps_osrm_name = st.selectbox(
                                        "Select a map:",
                                        map_options,
                                        index=0  # default index
                                    )
                                    if st.button("Select Map"):
                                        st.session_state.maps_osrm_name = maps_osrm_name
                                    
                                    if "maps_osrm_name" in st.session_state:
                                        st.success(f"Map selected: {st.session_state.maps_osrm_name}")
                                    
                                        st.write("Map selected:", maps_osrm_name)
                                        
                                        st.write("The simulation is ready to run. Press the button below to continue.")
                                        if st.button("Start simulation"):
                                            st.session_state.ready_for_simulation = True
                                        
                                        if "ready_for_simulation" in st.session_state:
                                            
                                            ###############################################
                                            #  Run the Caldera_CDM agent-itins simulation #
                                            ###############################################
                                            
                                            run_CDM_test_run( inputs_dir,
                                                              outputs_dir,
                                                              charging_models_dir,
                                                              maps_dir,
                                                              maps_osrm_name )
                                            
                                            # Loop over the new files in the outputs dir to add them to "st.session_state.user_working_files_set.add(uploaded_file_path)"
                                            for fnam in os.listdir(outputs_dir):
                                                full_path = os.path.join(outputs_dir, fnam)
                                                st.session_state.user_working_files_set.add(full_path)
                                            
                                            st.write("Simulation completed.")

                                            if( st.button("🔄 Start Over", on_click=back_to_start_of_app) ):
                                                st.rerun()








######
######
######
######
######
######
def do_prepare_OSRM_backend_maps():
    st.title("")
    st.write(
        "Please download an Open Street Maps '.osm.pbf' file from http://download.geofabrik.de/ " + \
        "and then place in the mounted maps directory."
    )
    if st.button("Refresh dropdown"):
        pass
    st.write("Please select the '.osm.pbf' you wish to process from the dropdown:")

    ## Loading all the map options from the maps folder and put here.
    osmpbf_options_set, full_path_osmpbf_options_set = generate_user_available_osm_pbf_set()
    no_selection_str = "** None Available **"
    if( len(osmpbf_options_set) == 0 ):
        osmpbf_options = [no_selection_str]
    else:
        osmpbf_options = list(osmpbf_options_set)

    ## Making a selection box for the user to select the map option.
    osmpbf_file_name = st.selectbox(
        "Select an .osm.pbf file:",
        osmpbf_options,
        index=0  # default index
    )
    
    if( osmpbf_file_name != no_selection_str ):
        ### Move forward from here.
        st.write("File selected: ",osmpbf_file_name)

        if st.button("Select File"):
            st.session_state.osmpbf_file_name = osmpbf_file_name
        
        if "osmpbf_file_name" in st.session_state:
            
            st.write("Please specify the minimum and maximum Latitude and Longitude box that contains "+ \
                     "the area of interest (where the itineraries will travel), and fully contained within '"+osmpbf_file_name+"'.")

            # Four numeric text boxes (actually numeric inputs)
            lat_min = st.number_input("Enter MINIMUM Latitude (horizontal line furthest South). Enter number between -179 and 179.", min_value=-179.1, max_value=179.1, value=0.0, step=0.001, format="%.3f")
            lat_max = st.number_input("Enter MAXIMUM Latitude (horizontal line furthest North). Enter number between -179 and 179.", min_value=-179.1, max_value=179.1, value=0.0, step=0.001, format="%.3f")
            lon_min = st.number_input("Enter MINIMUM Longitude (vertical line furthest West). Enter number between -179.999 and 180.000.", min_value=-179.999, max_value=180.000, value=0.0, step=0.001, format="%.3f")
            lon_max = st.number_input("Enter MAXIMUM Longitude (vertical line furthest East). Enter number between -179.999 and 180.000.", min_value=-179.999, max_value=180.000, value=0.0, step=0.001, format="%.3f")

            st.write("Please enter a name for this region box (one word, no spaces, only alphanumerica and underscores, but the first character must be a letter):")
            region_name = st.text_input("Name for region")
            
            if( lat_min < lat_max and lon_min < lon_max ):
                st.session_state.lat_min_str = str(lat_min)
                st.session_state.lat_max_str = str(lat_max)
                st.session_state.lon_min_str = str(lon_min)
                st.session_state.lon_max_str = str(lon_max)
                st.success("✅  Valid latitude and longitude limits.")
            else:
                st.error("ERROR: Maximum latitude must be greater than minimum latitude, and maximum longitude must be greater than minimum longitude.")
                if "lat_min_str" in st.session_state:
                    del st.session_state["lat_min_str"]
                if "lat_max_str" in st.session_state:
                    del st.session_state["lat_max_str"]
                if "lon_min_str" in st.session_state:
                    del st.session_state["lon_min_str"]
                if "lon_max_str" in st.session_state:
                    del st.session_state["lon_max_str"]
            
            pattern = r"^[A-Za-z][A-Za-z0-9_]*$"
            if region_name:
                if re.match(pattern, region_name):
                    st.success("Valid name ✅")
                    st.session_state.region_name = region_name
                else:
                    st.error(
                        "Invalid region name. Use only letters, numbers, and underscores.\n"
                        "Must start with a letter and cannot contain spaces."
                    )
                    if "region_name" in st.session_state:
                        del st.session_state["region_name"]
            
            
        
            if( "region_name" in st.session_state \
                        and "lat_min_str" in st.session_state \
                        and "lat_max_str" in st.session_state \
                        and "lon_min_str" in st.session_state \
                        and "lon_max_str" in st.session_state ):
                
                if st.button("Next"):
                    st.session_state.done_with_region_box_and_name = True
                
                if( "done_with_region_box_and_name" in st.session_state ):
                    
                    st.write("Running the commands to generate the maps data...")
                    
                    ###
                    ### Ok, now run the commands to generate the maps data.
                    ###

                    ## Running from within the Docker container:
                    path_to_maps_folder = maps_dir
                    path_to_osrm_vehicle_profiles_folder = "/app/CalderaFleet/osrm-backend/profiles"
                    osrm_vehicle_profile_filename = "car.lua"
                    original_osm_pbf_file_name = st.session_state.osmpbf_file_name
                    new_map_base_name = st.session_state.region_name

                    full_path_to_new_osm_base_name = str( Path(path_to_maps_folder) / new_map_base_name )
                    full_path_to_original_osm_pbf_file = str( Path(path_to_maps_folder) / original_osm_pbf_file_name )
                    full_path_to_osrm_vehicle_profile_file = str( Path(path_to_osrm_vehicle_profiles_folder) / osrm_vehicle_profile_filename )

                    print("")
                    print("")
                    print(" path_to_maps_folder:                      ", path_to_maps_folder )
                    print(" path_to_osrm_vehicle_profiles_folder:     ", path_to_osrm_vehicle_profiles_folder )
                    print(" osrm_vehicle_profile_filename:            ", osrm_vehicle_profile_filename )
                    print(" original_osm_pbf_file_name:               ", original_osm_pbf_file_name )
                    print(" new_map_base_name:                        ", new_map_base_name )
                    print("")
                    print("")

                    ## Run:     osmium extract -b -123.1,49.2,-122.5,49.3 -o output.osm input.osm.pbf
                    ## Run:     osrm-extract path/to/virginia-latest.osm -p path/to/osrm-backend/profiles/car.lua
                    ## Run:     osrm-contract "path/to/virginia-latest"
                    minmaxlonlat_parameter_string = str(lon_min)+","+str(lat_min)+","+str(lon_max)+","+str(lat_max)

                    command1 = ["osmium", "extract", "-b", minmaxlonlat_parameter_string, "-o", full_path_to_new_osm_base_name+".osm", full_path_to_original_osm_pbf_file]
                    command2 = ["osrm-extract",full_path_to_new_osm_base_name+".osm","-p",full_path_to_osrm_vehicle_profile_file]
                    command3 = ["osrm-contract","\""+full_path_to_new_osm_base_name+"\""]

                    print( " ".join(command1) )
                    result1 = subprocess.run(command1)

                    print( " ".join(command2) )
                    result2 = subprocess.run(command2)

                    print( " ".join(command3) )
                    result3 = subprocess.run(command3)

                    #####
                    ### Making the utah.osrm.valid_square.json file
                    #####
                    valid_square_dict = dict({
                        "long_min": lon_min,
                        "long_max": lon_max,
                        "lat_min": lat_min,
                        "lat_max": lat_max,
                        "comment": new_map_base_name+".osm"
                    })
                    json_path = Path(path_to_maps_folder) / str(new_map_base_name+".osrm.valid_square.json")
                    with open(json_path, "w") as f:
                        json.dump(valid_square_dict, f, indent=4)

                    st.write("Done.")
                    
                    if( st.button("🔄 Start Over", on_click=back_to_start_of_app) ):
                        st.rerun()
                







######
######
######
######
######
######
def do_ICM_power_profile_analysis():
    
    # data_load_state = st.text("Validating Data")
    # try:
    #     CE_data = load_csv(CE_uploaded_path)
    #     SE_data = load_csv(SE_uploaded_path)
    # except Exception as exc:
    #     st.error(f"Validation failed: {exc}")
    #     st.stop()
    # 
    # icm_scenarios = st.multiselect(
    #     "Select scenarios to run",
    #     ["Uncontrolled", "Time of Use Immediate", "Time of Use Random", "Random Start"],
    #     default=["Uncontrolled"],
    # )
    # 
    # icm_strategy_config = {}
    # for icm_strategy in icm_scenarios:
    #     icm_strategy_config[icm_strategy] = {}
    #     if icm_strategy == "Uncontrolled":
    #         icm_strategy_config[icm_strategy]["flat_price"] = flat_price
    #     elif icm_strategy == "Time of Use Immediate" or icm_strategy == "Time of Use Random":
    #         icm_strategy_config[icm_strategy]["wraps_midnight"] = wraps_midnight
    #         icm_strategy_config[icm_strategy]["win_start"] = win_start
    #         icm_strategy_config[icm_strategy]["win_end"] = win_end
    #     elif icm_strategy == "Random Start":
    #         icm_strategy_config[icm_strategy]["flat_price"] = flat_price
    #         icm_strategy_config[icm_strategy]["random_seed"] = random_seed
    # 
    # for icm_strategy in icm_scenarios:
    #     df = run_icm_sim(CE_data, SE_data, icm_strategy, icm_strategy_config[icm_strategy])

    st.title("ICM_power_profile_analysis button UNDER CONSTRUCTION!")
    if( st.button("🔄 Start Over", on_click=back_to_start_of_app) ):
        st.rerun()


def do_BESS_analysis():
    st.title("BESS button UNDER CONSTRUCTION!")
    if( st.button("🔄 Start Over", on_click=back_to_start_of_app) ):
        st.rerun()






######
######
######
######
######
######
def choose(mode: str):
    st.session_state.start_mode = mode
    st.session_state.page = "main"





###                      ###
###                      ###
###        ######        ###
###      ###    ###      ###
############    ############
############    ############
###      ###    ###      ###
###        ######        ###
###                      ###
###                      ###

st.subheader("User Files List")
with st.container(height=150):  # height in pixels
    items_list = list(st.session_state.user_working_files_set)
    items_list.sort()
    for item in items_list:
        st.write(item)

st.subheader("User Maps List")
with st.container(height=150):  # height in pixels
    items_list = []
    osmpbf_options_set, full_path_osmpbf_options_set = generate_user_available_osm_pbf_set()
    map_options_set, full_path_map_options_set = generate_user_available_maps_set()
    for item in full_path_osmpbf_options_set:
        items_list.append(item)
    for item in full_path_map_options_set:
        items_list.append(item)
    items_list.sort()
    for item in items_list:
        st.write(item)

path_MAPS_title = "Prepare Maps from Downloaded .osm.pbf File"
path_AGENTITIN_title = "Run Caldera_CDM Agent-Itineraries Simulation"
path_ICM_title = "Run Caldera_ICM Power Profile Analysis"
path_BESS_title = "Run Battery Storage System Analysis"
path_EXIT_title = "Exit"

# Start page buttons
start_page_disabled_buttons = (st.session_state.page != "start")
st.title("Choose What To Do")
col_MAPS, col_AGENTITIN, col_ICM, col_BESS, col_EXIT = st.columns(5)

with col_MAPS:
    st.button(path_MAPS_title, use_container_width=True, on_click=choose, args=("MAPS",), disabled=start_page_disabled_buttons)

with col_AGENTITIN:
    st.button(path_AGENTITIN_title, use_container_width=True, on_click=choose, args=("AGENTITIN",), disabled=start_page_disabled_buttons)

with col_ICM:
    st.button(path_ICM_title, use_container_width=True, on_click=choose, args=("ICM",), disabled=start_page_disabled_buttons)
    
with col_BESS:
    st.button(path_BESS_title, use_container_width=True, on_click=choose, args=("BESS",), disabled=start_page_disabled_buttons)

with col_EXIT:
    st.button(path_EXIT_title, use_container_width=True, on_click=choose, args=("EXIT",), disabled=start_page_disabled_buttons)




if st.session_state.start_mode == "START":
    st.stop()  # don't render the rest until they choose

elif st.session_state.start_mode == "MAPS":
    do_prepare_OSRM_backend_maps()

elif st.session_state.start_mode == "AGENTITIN":
    do_CDM_sim_with_individual_files_upload()

elif st.session_state.start_mode == "ICM":
    do_ICM_power_profile_analysis()

elif st.session_state.start_mode == "BESS":
    do_BESS_analysis()
    
elif st.session_state.start_mode == "EXIT":
    st.title("Goodbye!")
    st.info("You may now close this browser tab.")
    st.stop()

else:
    st.warning("No start mode selected.")

