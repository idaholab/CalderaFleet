import streamlit as st
from pathlib import Path
import uuid
import pandas as pd
import tempfile
import os
import zipfile
import json
import shutil

##from icm import run_icm_sim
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
GENERAL_CBM_PATH = SCRIPT_DIR.parent / "example_inputs" / "CBM" / "general_CBM"

cdm_scratch_dir = Path(tempfile.gettempdir())

st.set_page_config(
    page_title="CalderaFleet",
    page_icon=LOGO_PATH,
    layout="wide",
)

inject_button_styles()
render_logo(LOGO_PATH)

# 1) Initialize your "route" once
if "start_mode" not in st.session_state:
    st.session_state.start_mode = None   # or "a"/"b"
if "page" not in st.session_state:
    st.session_state.page = "start"      # "start" | "main"

def choose(mode: str):
    st.session_state.start_mode = mode
    st.session_state.page = "main"


#################################################################
# Create the CDM workspace temporary directory ONCE per session #
#################################################################
if "cdm_workspace_temp_dir" not in st.session_state:
    st.session_state.cdm_workspace_temp_dir_obj = tempfile.TemporaryDirectory()
    st.session_state.cdm_workspace_temp_dir = st.session_state.cdm_workspace_temp_dir_obj.name
cdm_workspace_temp_dir = st.session_state.cdm_workspace_temp_dir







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
    
    st.title("Upload file '"+name_of_file_to_upload+"'")
    
    os.makedirs(save_dir, exist_ok=True)
    
    ###################
    # Upload the file #
    ###################
    uploaded_file = st.file_uploader(
        instruction_to_user,
        type=type_file_ext_without_dot
    )
    
    if uploaded_file is not None:
        # Save uploaded file to where it goes.
        uploaded_file_path = os.path.join(save_dir, name_of_file_to_upload)
        with open(uploaded_file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        return True
    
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
def load_EVSE_types_and_levels( path_to_inputs_dir ):
    evse_df = pd.read_csv(
        os.path.join( path_to_inputs_dir, "charging_models", "EVSE_inputs.csv" ),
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
def load_EV_types_and_data( path_to_inputs_dir ):
    ev_df = pd.read_csv(
        os.path.join( path_to_inputs_dir, "charging_models", "EV_inputs.csv" ),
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
#  global.json
def create_global_json_file( path_to_inputs_dir, ce_class_names_list, timestep_selection_sec, evsetype_to_level_map ):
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
    with open( os.path.join( path_to_inputs_dir, "global.json" ), 'w') as json_file:
        json.dump(global_json_dict, json_file, indent=4)







######
######
######
######
######
######
# CBM files
def create_CBM_files( path_to_inputs_dir ):
    source_dir = GENERAL_CBM_PATH
    destination_dir = os.path.join( path_to_inputs_dir, "CBM", "general_CBM" )
    shutil.copytree(source_dir, destination_dir, dirs_exist_ok=True)







######
######
######
######
######
######
#  CE_class/<ce_class_name>/CE_class_inputs.json
#  CE_class/<ce_class_name>/energy_vs_time.csv
def create_CE_class_inputs_json_files( path_to_inputs_dir,
                                       ce_class_names_list,
                                       ce_class_to_id_map,
                                       ce_class_to_evtype_map,
                                       evtype_to_batterysizekWh_map,
                                       evtype_to_whpermile_map,
                                       evsetypes_to_level_map ):
    ce_class_dir = os.path.join( path_to_inputs_dir, "CE_class" )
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
######
######
def do_CDM_sim_with_individual_files_upload():
    
    # Create a directory to upload the files to
    uploads_path = str(Path(cdm_workspace_temp_dir) / "uploads")
    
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
    
    file_to_upload = "EV_inputs.csv"
    save_dir = os.path.join( cdm_workspace_temp_dir, "inputs", "charging_models" )
    success = do_file_upload( "Please upload '"+file_to_upload+"'.", file_to_upload, save_dir, "csv" )
    if( success ):
        st.session_state.upfile01 = file_to_upload
    
    if( "upfile01" in st.session_state ):
    
        file_to_upload = "EVSE_inputs.csv"
        save_dir = os.path.join( cdm_workspace_temp_dir, "inputs", "charging_models" )
        success = do_file_upload( "Please upload '"+file_to_upload+"'.", file_to_upload, save_dir, "csv" )
        if( success ):
            st.session_state.upfile02 = file_to_upload
        
        if( "upfile02" in st.session_state ):
        
            file_to_upload = "station.csv"
            save_dir = os.path.join( cdm_workspace_temp_dir, "inputs", "topology" )
            success = do_file_upload( "Please upload '"+file_to_upload+"'.", file_to_upload, save_dir, "csv" )
            if( success ):
                st.session_state.upfile03 = file_to_upload
            
            if( "upfile03" in st.session_state ):
            
                file_to_upload = "SE.csv"
                save_dir = os.path.join( cdm_workspace_temp_dir, "inputs", "topology" )
                success = do_file_upload( "Please upload '"+file_to_upload+"'.", file_to_upload, save_dir, "csv" )
                if( success ):
                    st.session_state.upfile04 = file_to_upload
                
                if( "upfile04" in st.session_state ):
                
                    file_to_upload = "itinerary_move_events_v2.csv"
                    save_dir = os.path.join( cdm_workspace_temp_dir, "inputs", "combined_itineraries" )
                    success = do_file_upload( "Please upload '"+file_to_upload+"'.", file_to_upload, save_dir, "csv" )
                    if( success ):
                        st.session_state.upfile05 = file_to_upload
                    
                    if( "upfile05" in st.session_state ):
                    
                        file_to_upload = "itinerary_initial_socs_v2.csv"
                        save_dir = os.path.join( cdm_workspace_temp_dir, "inputs", "combined_itineraries" )
                        success = do_file_upload( "Please upload '"+file_to_upload+"'.", file_to_upload, save_dir, "csv" )
                        if( success ):
                            st.session_state.upfile06 = file_to_upload
                        
                        if( "upfile06" in st.session_state ):
                            
                            file_to_upload = "itinerary_target_final_socs_v2.csv"
                            save_dir = os.path.join( cdm_workspace_temp_dir, "inputs", "combined_itineraries" )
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
                                ce_class_names_list, ce_class_to_id_map, ce_class_to_evtype_map = generate_CE_class_folders( os.path.join( cdm_workspace_temp_dir, "inputs" ) )
                                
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
                                
                                    path_to_inputs_dir = os.path.join( cdm_workspace_temp_dir, "inputs" )
                                
                                    # Load details about each EVSE_type
                                    evsetypes_to_level_map = load_EVSE_types_and_levels( path_to_inputs_dir )
                            
                                    # Load details about each EV_type
                                    evtype_to_batterysizekWh_map, evtype_to_whpermile_map = load_EV_types_and_data( path_to_inputs_dir )
                                
                                    # Generate the global.json
                                    create_global_json_file( path_to_inputs_dir, ce_class_names_list, timestep_selection_sec, evsetypes_to_level_map )
                                
                                    # Generate the CBM files.
                                    create_CBM_files( path_to_inputs_dir )
                                    
                                    # Generate the CE_class files
                                    create_CE_class_inputs_json_files( path_to_inputs_dir,
                                                                       ce_class_names_list,    #  ce_class_names_list,
                                                                       ce_class_to_id_map,     #  ce_class_to_id_map,
                                                                       ce_class_to_evtype_map, #  ce_class_to_evtype_map,
                                                                       evtype_to_batterysizekWh_map, #  evtype_to_batterysizekWh_map,
                                                                       evtype_to_whpermile_map,      #  evtype_to_whpermile_map
                                                                       evsetypes_to_level_map        #  evsetypes_to_level_map
                                                                    )
                                
                                    # Show extracted file structure
                                    st.subheader("Uploaded files")
                                    for path in Path(cdm_workspace_temp_dir).rglob("*"):
                                        st.text(path.relative_to(cdm_workspace_temp_dir))
                                    st.title("Above are the files!")
                        

            
            





path_A_title = "Run Example Agent-Itineraries Simulation with Caldera_CDM"
path_B_title = "Exit"

# 2) Start page buttons
start_page_disabled_buttons = (st.session_state.page != "start")
st.title("Choose What To Do")
col1, col2 = st.columns(2)
with col1:
    st.button(path_A_title, use_container_width=True, on_click=choose, args=("B",), disabled=start_page_disabled_buttons)

with col2:
    st.button(path_B_title, use_container_width=True, on_click=choose, args=("A",), disabled=start_page_disabled_buttons)

if st.session_state.page == "start":
    st.stop()  # don't render the rest until they choose

#####
#####

if st.session_state.start_mode == "A":
    st.title("Goodbye!")

elif st.session_state.start_mode == "B":
    do_CDM_sim_with_individual_files_upload()

else:
    st.warning("No start mode selected.")

