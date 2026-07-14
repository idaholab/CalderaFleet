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
from io import BytesIO
import zipfile
from datetime import datetime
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
    LOGO_PATH,
    DEBUG_MODE,
    arcDistanceOnEarthSphere,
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

from app.user_friendly_files_process import (
    process_user_friendly_routes_analysis_inputs_from_excel_file_with_sheets,
    process_CDM_outputs_to_prepare_for_ICM,
    copy_inputs_files_into_cdm_inputs_dir_folder_structure,
    process_user_friendly_routes_analysis_inputs_from_df_dataframes_dict,
    convert_fleet_route_details_dataframe_to_user_facing_version
)

from app.workflows.load_fleet_route_viability_analysis.cdm_input_files_process import (
    create_global_json_file,
    create_CBM_files,
    create_costs_files,
    create_station_usage_files,
    create_CE_class_inputs_json_files,
    create_CE_class_folders
)

from app.validation import (
    validate_electric_vehicle_types_dataframe,
    ELECTRIC_VEHICLE_TYPES_BASE_NAME,
    CHARGER_TYPES_BASE_NAME,
    FLEET_VEHICLES_BASE_NAME,
    LOCATIONS_BASE_NAME,
    TRIPS_BASE_NAME,
    DWELL_CHARGING_BASE_NAME,
    MIDROUTE_CHARGING_BASE_NAME
)

st.set_page_config(
    page_title="CalderaFleet",
    page_icon=LOGO_PATH,
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .sidebar-closed-hint {
        display: none;
        align-items: center;
        gap: 0.5rem;
        padding: 0.65rem 0.85rem;
        margin-bottom: 1rem;
        border-left: 4px solid #ff4b4b;
        border-radius: 0.25rem;
        background: rgba(255, 75, 75, 0.08);
    }

    body:has(
        [data-testid="stSidebar"][aria-expanded="false"]
    ) .sidebar-closed-hint {
        display: flex;
    }
    </style>

    <div class="sidebar-closed-hint">
        <span aria-hidden="true">←</span>
        <span><strong>Inputs are hidden.</strong>
        Open the sidebar to configure them.</span>
    </div>
    """,
    unsafe_allow_html=True,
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
        if st.button(
                "Back to Home",
                icon=":material/home:",
                key="back_to_home_01",
            ):
            st.switch_page("home.py")
    except Exception:
        st.caption("Home navigation is available when this workflow is opened from the main app.")
with startover_col:
    if( st.button("Start Over", icon=":material/restart_alt:", on_click=start_over, key="start_over_01") ):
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
    if st.button("Verify File Selection",key=str(file_upload_key), disabled=(uploaded_file is None)):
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

# VERSION 4:
st.text("Running an agent-based simulation with Caldera CDM to ensure fleet vehicles have sufficient "
        "battery capacity and charging infrastructure availability to complete their routes. "
        "Vehicle battery and charging infrastructure characteristics are adjustable to allow the user to explore multiple possibilities.")

st.divider()

st.text( "Please begin by uploading inputs in the sidebar to the left." )

st.divider()
with st.sidebar:
    
    if DEBUG_MODE:
        st.divider()
        st.text("Temp dir:   "+str(st.session_state.workspace_temp_dir))
        st.divider()
    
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

if( "optional_sheets_not_included_by_user_list" in st.session_state.pageCDM_session_state ):
    optional_sheets_not_included_by_user_list = st.session_state.pageCDM_session_state["optional_sheets_not_included_by_user_list"]
else:
    optional_sheets_not_included_by_user_list = []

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
                                                    "The format that this file must conform to is described in the documentation." )
        if( success ):
            st.session_state.pageCDM_session_state["uf_combined_upfile01"] = file_to_upload
        
        all_uf_combined_files_uploaded = (
            "uf_combined_upfile01" in st.session_state.pageCDM_session_state
        )
        if( all_uf_combined_files_uploaded ):
            
            if( "dict_with_uf_dataframes" not in st.session_state.pageCDM_session_state ):
                dict_with_uf_dataframes, station_id_to_location_id_map, first_monday_morning_before_earliest_datetime, optional_sheets_not_included_by_user_list = \
                        process_user_friendly_routes_analysis_inputs_from_excel_file_with_sheets(
                                                                    simplecsv_inputs_dir,
                                                                    PATH_TO_DEFAULT_CHARGING_MODELS,
                                                                    os.path.join( uf_inputs_dir, "cdm_agent_itins_sim_uf_inputs.xlsx" ) )
                st.session_state.pageCDM_session_state["dict_with_uf_dataframes"] = dict_with_uf_dataframes
                st.session_state.pageCDM_session_state["station_id_to_location_id_map"] = station_id_to_location_id_map
                st.session_state.pageCDM_session_state["first_monday_morning_before_earliest_datetime"] = first_monday_morning_before_earliest_datetime
                st.session_state.pageCDM_session_state["optional_sheets_not_included_by_user_list"] = optional_sheets_not_included_by_user_list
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




#############################
## Map of routes locations ##
#############################

st.subheader("Map of routes locations:")

locs_to_plot_sel_ALL = "All Locations"
locs_to_plot_sel_WP = "All Route Waypoint Locations"
locs_to_plot_sel_DW = "Dwell Charging Locations"
locs_to_plot_sel_MIDR = "Midroute Charging Locations"
which_locs_to_plot_options = [
    locs_to_plot_sel_ALL,
    locs_to_plot_sel_WP,
    locs_to_plot_sel_DW,
    locs_to_plot_sel_MIDR
]
locs_to_plot_selection = st.selectbox(
    "Locations Map Filter Option:",
    which_locs_to_plot_options,
    index=0  # default index
)

marker_size_sel_Small = "Small"
marker_size_sel_Medium = "Medium"
marker_size_sel_Large = "Large"
marker_size_sel_options = [
    marker_size_sel_Small,
    marker_size_sel_Medium,
    marker_size_sel_Large
]
scatter_marker_size_selection_string = st.selectbox(
    "Marker Size Option:",
    marker_size_sel_options,
    index=2  # default index
)
if( scatter_marker_size_selection_string == marker_size_sel_Small ):
    scatter_marker_size_selection_int = 3
elif( scatter_marker_size_selection_string == marker_size_sel_Medium ):
    scatter_marker_size_selection_int = 6
elif( scatter_marker_size_selection_string == marker_size_sel_Large ):
    scatter_marker_size_selection_int = 9
else:
    scatter_marker_size_selection_int = 9

# --- helper function ---
def collect_lon_lat_pairs_based_on_selection( parameter_locs_to_plot_selection ):
    if( parameter_locs_to_plot_selection == locs_to_plot_sel_ALL or parameter_locs_to_plot_selection == locs_to_plot_sel_WP ):
        #############################################
        ### Collect all the lon,lat pairs of all  ###
        ### the move-events and then plot them. #####
        #############################################
        lon_lat_pairs_set = set()
        stations_long = stations_df["long"].to_list()
        stations_lat = stations_df["lat"].to_list()
        start_long = move_events_df["start_long"].to_list()
        start_lat = move_events_df["start_lat"].to_list()
        end_long = move_events_df["end_long"].to_list()
        end_lat = move_events_df["end_lat"].to_list()
        if( parameter_locs_to_plot_selection == locs_to_plot_sel_ALL ):
            for kkk in range(0,len(stations_df)):
                ## We only add the station location if it's not at lat,lon (0.0,0.0) which we ignore.
                if( numpy.abs( stations_long[kkk] - 0.0 ) > 1e-9 and numpy.abs( stations_lat[kkk] - 0.0 ) > 1e-9 ):
                    lon_lat_pairs_set.add( (stations_long[kkk],stations_lat[kkk]) )
        if( parameter_locs_to_plot_selection == locs_to_plot_sel_ALL or parameter_locs_to_plot_selection == locs_to_plot_sel_WP  ):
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
        if( parameter_locs_to_plot_selection == locs_to_plot_sel_ALL ):
            marker_fill_color = [0,0,255]
        elif( parameter_locs_to_plot_selection == locs_to_plot_sel_WP ):
            marker_fill_color = [120,96,57]
        else:
            print("ERROR: We shouldn't get here. 4sderc323dsse")
            exit(1)
    else:
        ###
        # The lon lats for just each type of station
        ###
        locations_df = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][LOCATIONS_BASE_NAME]
        dwellch_df = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME]
        midroutech_df = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME]
        locid_to_lon_map = locations_df.set_index("location_id")["longitude"].to_dict()
        locid_to_lat_map = locations_df.set_index("location_id")["latitude"].to_dict()
        all_dwellch_locids = dwellch_df["location_id"].to_list()
        all_midroutech_locids = midroutech_df["location_id"].to_list()
        dwellch_lons_arr = []
        dwellch_lats_arr = []
        for locid in all_dwellch_locids:
            dwellch_lons_arr.append( locid_to_lon_map[locid] )
            dwellch_lats_arr.append( locid_to_lat_map[locid] )
        midroutech_lons_arr = []
        midroutech_lats_arr = []
        for locid in all_midroutech_locids:
            midroutech_lons_arr.append( locid_to_lon_map[locid] )
            midroutech_lats_arr.append( locid_to_lat_map[locid] )
        if( parameter_locs_to_plot_selection == locs_to_plot_sel_DW ):
            newlonlats_data_dict = dict({ "lat":dwellch_lats_arr,"lon":dwellch_lons_arr })
            marker_fill_color = [0,140,0]
        elif( parameter_locs_to_plot_selection == locs_to_plot_sel_MIDR ):
            newlonlats_data_dict = dict({ "lat":midroutech_lats_arr,"lon":midroutech_lons_arr })
            marker_fill_color = [255,0,0]
        else:
            print("ERROR! Locs-to-plot selection not valid.")
            exit(1)
        newlonlats_df = pd.DataFrame.from_dict(newlonlats_data_dict)
    return newlonlats_df,marker_fill_color

all_lonlats_df,_ = collect_lon_lat_pairs_based_on_selection( locs_to_plot_sel_ALL )
newlonlats_df,marker_fill_color = collect_lon_lat_pairs_based_on_selection( locs_to_plot_selection )

# ####
# #### Map Option 1
# ####
# st.map(newlonlats_df, size=150)

####
#### Map Option 2
####
def get_zoom(df, lat_col="lat", lon_col="lon", padding=0.2):
    if( len(df) > 0 ):
        lat_range = df[lat_col].max() - df[lat_col].min()
        lon_range = df[lon_col].max() - df[lon_col].min()
        max_range = 2.25*max(lat_range, lon_range) + padding
        zoom = math.log2(360 / max_range)
        return max(0, min(20, round(zoom, 1)))  # clamp between 0-20
    else:
        return 1.0
scatter_layer = pdk.Layer(
    "ScatterplotLayer",
    data=newlonlats_df,
    get_position=["lon", "lat"],
    get_radius=150,
    radius_min_pixels=scatter_marker_size_selection_int,
    radius_max_pixels=scatter_marker_size_selection_int,
    get_fill_color=marker_fill_color,
)
view = pdk.ViewState(
    latitude=all_lonlats_df["lat"].mean(),
    longitude=all_lonlats_df["lon"].mean(),
    zoom=get_zoom(all_lonlats_df),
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
        "charger_type",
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
    checkbox_label="Show '"+ELECTRIC_VEHICLE_TYPES_BASE_NAME+"' Data",
    subheader=ELECTRIC_VEHICLE_TYPES_BASE_NAME,
    df=create_temporary_copy_veh_types_dataframe_with_range_added(
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][ELECTRIC_VEHICLE_TYPES_BASE_NAME]
        ),
    checked=False
)
optional_charger_types_sheet_info_message = ""
if( CHARGER_TYPES_BASE_NAME in optional_sheets_not_included_by_user_list ):
    optional_charger_types_sheet_info_message = "NOTE: The optional '"+CHARGER_TYPES_BASE_NAME+"' sheet was not included "+ \
                                                "in the input file, so default values were used. See the documentation for more details."
show_optional_dataframe(
    checkbox_label="Show '"+CHARGER_TYPES_BASE_NAME+"' Data",
    subheader=CHARGER_TYPES_BASE_NAME,
    df=st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][CHARGER_TYPES_BASE_NAME],
    checked=False,
    widgetkey="",
    optional_info_message=optional_charger_types_sheet_info_message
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
optional_dwell_charging_sheet_info_message = ""
dwellchging_df = create_temporary_copy_dwell_or_midroute_charging_dataframe_with_location_names_added(
    st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME],
    st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][LOCATIONS_BASE_NAME]
)
if( DWELL_CHARGING_BASE_NAME in optional_sheets_not_included_by_user_list and len(dwellchging_df) == 0 ):
    optional_dwell_charging_sheet_info_message = "NOTE: The optional '"+DWELL_CHARGING_BASE_NAME+"' sheet was not included in the input file. "+ \
                                                 "As a result, no dwell charging will be available in the simulation unless added using the 'Inputs Adjustment' "+ \
                                                 "section below, or the input file is edited appropriately. See the documentation for more details."
show_optional_dataframe(
    checkbox_label="Show '"+DWELL_CHARGING_BASE_NAME+"' Data",
    subheader=DWELL_CHARGING_BASE_NAME,
    df=dwellchging_df,
    checked=False,
    widgetkey="",
    optional_info_message=optional_dwell_charging_sheet_info_message
)
if( MIDROUTE_CHARGING_BASE_NAME in st.session_state.pageCDM_session_state["dict_with_uf_dataframes"] and \
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME] is not None ):
    optional_midroute_charging_sheet_info_message = ""
    midrt_chging_df = create_temporary_copy_dwell_or_midroute_charging_dataframe_with_location_names_added(
        st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME],
        st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][LOCATIONS_BASE_NAME]
    )
    if( MIDROUTE_CHARGING_BASE_NAME in optional_sheets_not_included_by_user_list and len(midrt_chging_df) == 0 ):
        optional_midroute_charging_sheet_info_message = "NOTE: The optional '"+MIDROUTE_CHARGING_BASE_NAME+"' sheet was not included in the input file. "+ \
            "As a result, no midroute charging will be available in the simulation unless added to existing locations using the 'Inputs Adjustment' section below. "+ \
            "To add midroute charging to new locations, edit the input file appropriately and start again. See the documentation for more details."
    show_optional_dataframe(
        checkbox_label="Show '"+MIDROUTE_CHARGING_BASE_NAME+"' Data",
        subheader=MIDROUTE_CHARGING_BASE_NAME,
        df=midrt_chging_df,
        checked=False,
        widgetkey="",
        optional_info_message=optional_midroute_charging_sheet_info_message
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
def reset_sim_completed_flags( additional_flags_to_remove=[] ):
    if( "ready_for_simulation" in st.session_state.pageCDM_session_state ):
        del st.session_state.pageCDM_session_state["ready_for_simulation"]
    if( "simulation_completed" in st.session_state.pageCDM_session_state ):
        del st.session_state.pageCDM_session_state["simulation_completed"]
    if( len(additional_flags_to_remove) > 0 ):
        for flag in additional_flags_to_remove:
            if flag in st.session_state.pageCDM_session_state:
                del st.session_state.pageCDM_session_state[flag]

# -- helper function --
def reprocess_inputs_after_inputs_adjustment():
    #########################
    #########################
    process_user_friendly_routes_analysis_inputs_from_df_dataframes_dict( simplecsv_inputs_dir,
                                                         PATH_TO_DEFAULT_CHARGING_MODELS,
                                                         st.session_state.pageCDM_session_state["dict_with_uf_dataframes"] )
    copy_inputs_files_into_cdm_inputs_dir_folder_structure( simplecsv_inputs_dir, cdm_inputs_dir )
    reset_sim_completed_flags()
    #########################
    #########################
    
if( val_to_modify_selection == sel0 ):
    ## We don't do anything for this one. The user must select an option.
    pass

elif( val_to_modify_selection == sel1 ):
    ##################################
    ## Vehicle-Type Characteristics ##
    ##################################
    vehicle_types_list = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][ELECTRIC_VEHICLE_TYPES_BASE_NAME]["vehicle_type"].to_list()
    vehtype_to_batsizekWh_map = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][ELECTRIC_VEHICLE_TYPES_BASE_NAME].set_index("vehicle_type")["battery_size_kWh"].to_dict()
    vehtype_to_efficiencymilesperkwh_map = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][ELECTRIC_VEHICLE_TYPES_BASE_NAME].set_index("vehicle_type")["efficiency_miles_per_kWh"].to_dict()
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
            tmpdf = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][ELECTRIC_VEHICLE_TYPES_BASE_NAME]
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
                    
                    st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][ELECTRIC_VEHICLE_TYPES_BASE_NAME].at[rowindex, "battery_size_kWh"] = new_battery_capacity_kWh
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
                    st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][ELECTRIC_VEHICLE_TYPES_BASE_NAME].at[rowindex, "efficiency_miles_per_kWh"] = new_efficiency_miles_per_kWh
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
        EVtypes_list = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][ELECTRIC_VEHICLE_TYPES_BASE_NAME]["vehicle_type"].to_list()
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
        
        all_evse_types_list = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][CHARGER_TYPES_BASE_NAME]["charger_type"].to_list()
            
        ## Public
        public_evsetype_to_count_map = dict()
        public_evsetype_to_new_count_map = dict()
        for evse_type in all_evse_types_list:
            tmpdf_public = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME]
            tmpdf_public = tmpdf_public[ tmpdf_public["location_id"].astype(str) == str(location_id_selection) ]
            tmpdf_public = tmpdf_public[ tmpdf_public["charger_type"] == evse_type ]
            if( len(tmpdf_public) > 0 ):
                public_evsetype_to_count_map[evse_type] = int(tmpdf_public.set_index("charger_type")["number_of_ports"].to_dict()[evse_type])
            else:
                public_evsetype_to_count_map[evse_type] = 0
            public_evsetype_to_new_count_map[evse_type] = public_evsetype_to_count_map[evse_type]
        
        ## Private
        private_evsetype_to_count_map = dict()
        private_evsetype_to_new_count_map = dict()
        for evse_type in all_evse_types_list:
            tmpdf_private = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME]
            tmpdf_private = tmpdf_private[ tmpdf_private["location_id"].astype(str) == str(location_id_selection) ]
            tmpdf_private = tmpdf_private[ tmpdf_private["charger_type"] == evse_type ]
            if( len(tmpdf_private) > 0 ):
                private_evsetype_to_count_map[evse_type] = int(tmpdf_private.set_index("charger_type")["number_of_ports"].to_dict()[evse_type])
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
                #st.text("charger_type: "+str(evse_type)+"   port count: "+str(public_evsetype_to_count_map[evse_type]))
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
                #st.text("charger_type: "+str(evse_type)+"   port count: "+str(private_evsetype_to_count_map[evse_type]))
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
                evse_type = str(row["charger_type"].item())
                public_locid_evse_pair_to_rowindex_map[ (loc_id,evse_type) ] = rowindex
            
            # Private
            for rowindex in range(0,len(tmpdf_private)):
                row = tmpdf_private.iloc[[rowindex]]
                loc_id = int(row["location_id"].item())
                evse_type = str(row["charger_type"].item())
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
                            "charger_type": evse_type,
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
                            "charger_type": evse_type,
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
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME].sort_values(by=["location_id","charger_type"], inplace=True)
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][MIDROUTE_CHARGING_BASE_NAME].reset_index(drop=True, inplace=True)  ## <--- This is to make sure the row indices are still in original order 0,1,2,3... etc. 
            
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME].drop(index=private_indices_of_rows_to_remove, inplace=True)
            st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][DWELL_CHARGING_BASE_NAME].sort_values(by=["location_id","charger_type"], inplace=True)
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

st.divider()
st.divider()
##################################
### (End of Inputs adjustment) ###
##################################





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

    ADD_NEW_MAP_TO_LIST_TEXT = "Add New Map to List..."

    st.subheader("Choose an OSRM map that includes the region covered by the routes (used during simulation).")
    st.text("You may download or process a new map if required by pressing the '"+ADD_NEW_MAP_TO_LIST_TEXT+"' button.")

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
        if st.button("Verify Map Selection"):
            st.session_state.pageCDM_session_state["maps_osrm_name"] = maps_osrm_name
            reset_sim_completed_flags()
            st.rerun()
    with mcol2:
        if st.button(ADD_NEW_MAP_TO_LIST_TEXT, key="link_to_osrm_map_load"):
            osrm_workflow = st.session_state.workflows_dict["osrm_map_load"]
            st.session_state["selected_workflow"] = osrm_workflow["key"]
            st.switch_page(osrm_workflow["target_page"])

if "maps_osrm_name" not in st.session_state.pageCDM_session_state:
    ## Adding more vertical space so the user can scroll down to see the drop-down options when there's lots of maps.
    with st.sidebar:
        for jjj in range(0,2*len(map_options)):
            st.write("")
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

    st.subheader("Select a simulation timestep.")
    st.text("The default 1-minute timestep works best for most use-cases. "
            "Shorter timestemps are best reserved for large simulations with hundreds of "
            "vehicles where many arrival and departure events may occur at nearly the same time.")

    ## Making a selection box for the user to select the timestep
    TIMESTEP_OPTION_ONE_MINUTE = "1 minute"
    TIMESTEP_OPTION_THIRTY_SECONDS = "30 seconds"
    TIMESTEP_OPTION_TEN_SECONDS = "10 seconds"
    timestep_options = [
        TIMESTEP_OPTION_ONE_MINUTE,
        TIMESTEP_OPTION_THIRTY_SECONDS,
        TIMESTEP_OPTION_TEN_SECONDS
    ]
    timestep_str_selection = st.selectbox(
        "Simulation time step:",
        timestep_options,
        index=0  # default index
    )
    def convert_timestep_str_to_float( ts_str ):
        if( ts_str == TIMESTEP_OPTION_TEN_SECONDS ):
            return 10.0
        elif( ts_str == TIMESTEP_OPTION_THIRTY_SECONDS ):
            return 30.0
        elif( ts_str == TIMESTEP_OPTION_ONE_MINUTE ):
            return 60.0
        else:
            return 30.0
    if st.button("Select Timestep"):
        timestep_selection_sec = convert_timestep_str_to_float( timestep_str_selection )
        st.session_state.pageCDM_session_state["timestep_selection_sec"] = timestep_selection_sec
        reset_sim_completed_flags()
        st.rerun()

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
    st.text("Please select a simulation length long enough to ensure all routes have time to complete.")

    simulation_length_days = int(st.number_input(
        "Simulation length (number of days)",
        min_value=1,
        value=approx_sim_n_days,
        step=1
    ))

    if st.button("Verify selection of simulation length (number of days)"):
        st.session_state.pageCDM_session_state["cdm_simulation_length_days_selection"] = simulation_length_days
        reset_sim_completed_flags()
        st.rerun()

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
create_CBM_files( cdm_inputs_dir, GENERAL_CBM_PATH )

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

if not st.session_state.pageCDM_session_state.get("simulation_completed", False):
    ##### The spinner wasn't working for me so I'll just leave
    ##### this here to try fixing it another day.
    # with st.sidebar:
    #     spinner_slot = st.empty()
    #     with spinner_slot:
    #        with st.spinner("Running simulation...", show_time=True):
    run_CDM_test_run( str(cdm_inputs_dir),
                      str(cdm_outputs_dir),
                      str(charging_models_dir),
                      str(st.session_state.maps_dir),
                      maps_osrm_name,
                      simulation_length_days,
                      "private_stations.csv" )


# Process output files to prepare for ICM.
process_CDM_outputs_to_prepare_for_ICM( st.session_state.pageCDM_session_state["dict_with_uf_dataframes"],
                                        st.session_state.pageCDM_session_state["station_id_to_location_id_map"],
                                        st.session_state.pageCDM_session_state["first_monday_morning_before_earliest_datetime"],
                                        cdm_outputs_dir,
                                        foricm_outputs_dir )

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

# Getting the list of all vehicle ids.
vehicle_ids_list = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][FLEET_VEHICLES_BASE_NAME]["vehicle_id"].to_list()

# Reading in the 'agents_SOC_history_data' file:
## CE_class_id,CE_class_name,itinerary_name,cdm_waypoint_id,cdm_location_id,waypoint_type,latitude,longitude,time_sec,distance_so_far_miles,
##      distance_just_traveled_miles,soc,charge_event_occured,battery_energy_change_kWh,EVSE_type,itinerary_status
sochdf = pd.read_csv( os.path.join( cdm_outputs_dir, "agents_SOC_history_data.csv" ), keep_default_na = False, index_col = False )

# Reading in the end-of-sim-data csv file to a dataframe.
aedf = pd.read_csv( os.path.join( cdm_outputs_dir, "agents_end_of_sim_data.csv" ), keep_default_na = False, index_col = False )
vehicle_id_to_completed_map = aedf.set_index("itinerary_name")["status"].to_dict()
vehicle_id_to_end_soc_map = aedf.set_index("itinerary_name")["SOC"].to_dict()  ## <-- "SOC" here is defined from 0 to 1.

# This is a helper-function to efficiently
# determine the minimum SOC that each vehicle encountered
# throughout it's route.
def compute_vehicle_id_to_minimum_soc_map():
    vehicle_id_to_minimum_soc_map = dict()
    tmp_vehicle_id_list = sochdf["itinerary_name"].to_list()
    current_soc_list = sochdf["soc"].to_list()
    for vid in vehicle_ids_list:
        # initially set the 'minimum_soc' for each vehicle to a large value
        vehicle_id_to_minimum_soc_map[vid] = 9999999999.9
    # loop over each line and adjust the 'minimum_soc' for each vehicle
    # appropriately.
    for ii in range(0,len(sochdf)):
        vid = tmp_vehicle_id_list[ii]
        cur_soc = current_soc_list[ii]
        if( cur_soc < vehicle_id_to_minimum_soc_map[vid] ):
            vehicle_id_to_minimum_soc_map[vid] = cur_soc
    return vehicle_id_to_minimum_soc_map
## Create the map from vehicle_id to minimum_soc encountered over the whole itinerary.
vehicle_id_to_minimum_soc_map = compute_vehicle_id_to_minimum_soc_map()




# The max number before we can't plot all of them anymore.
MAX_N_VEHICLES_TO_PLOT = 500



def check_to_see_if_we_have_correct_OSRM_map():
    waypoint_types_list = sochdf["waypoint_type"].to_list()
    lats_list = sochdf["latitude"].to_list()
    lons_list = sochdf["longitude"].to_list()
    distance_just_traveled_miles_list = sochdf["distance_just_traveled_miles"].to_list()
    number_of_problems_found = 0
    we_have_correct_map = True
    for i in range(0,len(sochdf)-1):
        if( waypoint_types_list[i] == "WaypointType::Departure" ):
            lon0 = lons_list[i]
            lat0 = lats_list[i]
            lon1 = lons_list[i+1]
            lat1 = lats_list[i+1]
            crow_flies_distance_miles = arcDistanceOnEarthSphere( lon0, lat0, lon1, lat1 )
            dist_just_traveled_miles = distance_just_traveled_miles_list[i+1]
            if( crow_flies_distance_miles > 0.5 and dist_just_traveled_miles < 0.001 ):
                number_of_problems_found += 1
        if( number_of_problems_found > 10 ):
            we_have_correct_map = False
            break
    return we_have_correct_map
WE_HAVE_CORRECT_OSRM_MAP = check_to_see_if_we_have_correct_OSRM_map()
WRONG_OSRM_MAP_ERROR_STRING = "WARNING: Routes may be going outside range of OSRM map data! " \
                              "Multiple routes distances show zero when they should be much futher. " \
                              "Did you select the correct OSRM Map?"

##############################################
## Show OSRM Wrong Map warning if necessary ##
##############################################
if( not WE_HAVE_CORRECT_OSRM_MAP ):
    st.error(WRONG_OSRM_MAP_ERROR_STRING)



st.divider()

st.subheader("Select which vehicles to display. (No selection will select all vehicles)")

selected_vehicles_ids_list = st.multiselect(
    "Select vehicles to display",
    options=vehicle_ids_list,
    default=[],
)
if( len(selected_vehicles_ids_list) == 0 ):
    selected_vehicles_ids_list = vehicle_ids_list

ALL_ROUTES = "All Routes"
COMPLETED_ROUTE_OPTION = "Completed Routes"
FAILED_TO_COMPLETE_ROUTE_OPTION = "Failed or Incompleted Routes"
ROUTES_ENDING_BELOW_FIFTY_PERCENT = "Routes Ending Below 50% SOC"
ROUTES_ENCOUNTERING_BELOW_TWENTY_PERCENT = "Routes That At Any Point Went Below 20% SOC"
ROUTES_ENCOUNTERING_BELOW_TEN_PERCENT = "Routes That At Any Point Went Below 10% SOC"
filter_based_on_completion_option = st.selectbox(
    "Filter based on route completion:",
    [
        ALL_ROUTES,
        COMPLETED_ROUTE_OPTION,
        FAILED_TO_COMPLETE_ROUTE_OPTION,
        ROUTES_ENDING_BELOW_FIFTY_PERCENT,
        ROUTES_ENCOUNTERING_BELOW_TWENTY_PERCENT,
        ROUTES_ENCOUNTERING_BELOW_TEN_PERCENT
    ],
    index=0
)
to_remove = set()
if( filter_based_on_completion_option == COMPLETED_ROUTE_OPTION ):
    for vid in selected_vehicles_ids_list:
        if( vehicle_id_to_completed_map[vid] != "StatusType::Complete" ):
            to_remove.add(vid)
elif( filter_based_on_completion_option == FAILED_TO_COMPLETE_ROUTE_OPTION ):
    for vid in selected_vehicles_ids_list:
        if( vehicle_id_to_completed_map[vid] == "StatusType::Complete" ):
            to_remove.add(vid)
elif( filter_based_on_completion_option == ROUTES_ENDING_BELOW_FIFTY_PERCENT ):
    for vid in selected_vehicles_ids_list:
        if( vehicle_id_to_end_soc_map[vid] >= 0.5 ):
            to_remove.add(vid)
elif( filter_based_on_completion_option == ROUTES_ENCOUNTERING_BELOW_TWENTY_PERCENT ):
    for vid in selected_vehicles_ids_list:
        if( vehicle_id_to_minimum_soc_map[vid] >= 0.2 ):
            to_remove.add(vid)
elif( filter_based_on_completion_option == ROUTES_ENCOUNTERING_BELOW_TEN_PERCENT ):
    for vid in selected_vehicles_ids_list:
        if( vehicle_id_to_minimum_soc_map[vid] >= 0.1 ):
            to_remove.add(vid)
else:
    pass # Don't remove any
if( len(to_remove) > 0 ):
    selected_vehicles_ids_list = [x for x in selected_vehicles_ids_list if x not in to_remove]

st.divider()




#############################################
#############################################
######### RESULTS PLOTS AND CHARTS  #########
#############################################
#############################################

if( len(selected_vehicles_ids_list) == 0 ):
    st.warning("No routes are selected.")
else:

    # Filterning to just the vehicles we want to plot.
    if( len(selected_vehicles_ids_list) < len(vehicle_ids_list) ):
        aedf = aedf[ aedf["itinerary_name"].isin(set(selected_vehicles_ids_list))]


    ###############################################################
    ## Bar-chart or tables showing end-of-sim SOC and completion ##
    ###############################################################

    if( len(selected_vehicles_ids_list) <= MAX_N_VEHICLES_TO_PLOT ):
        st.info("Showing results for "+str(len(selected_vehicles_ids_list))+" routes.")

        ## Get the data
        soc_values_dict = aedf.set_index("itinerary_name")["SOC"].to_dict()
        soc_values = [soc_values_dict[x]*100.0 for x in selected_vehicles_ids_list]

        status_dict = aedf.set_index("itinerary_name")["status"].to_dict()
        label_string_list = []
        for svid in selected_vehicles_ids_list:
            base_status_string = status_dict[svid][12:]
            if( base_status_string == "Complete" ):
                base_status_string = "Route Completed"
            elif( base_status_string == "Stranded" ):
                base_status_string = "Vehicle Stranded"
            elif( base_status_string == "Incomplete" ):
                base_status_string = "Sim Ended Before Route Completed"
            label_string_list.append( "   "+base_status_string )

        # --- Build the chart ---
        fig = go.Figure()

        BAR_HEIGHT = 20   # pixels per vehicle — increase for chunkier bars
        MIN_HEIGHT = 600  # floor so the chart never looks empty
        fig_height = max(MIN_HEIGHT, BAR_HEIGHT * len(selected_vehicles_ids_list))
        actual_approx_bar_height = fig_height / len(selected_vehicles_ids_list)

        fig.add_trace(go.Bar(
            x=soc_values,
            y=[float(ind_j+1.0) for (ind_j,vid) in enumerate(selected_vehicles_ids_list)],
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

        # Add bar labels at the left edge of each bar
        fig.add_trace(go.Scatter(
            x=[0] * len(selected_vehicles_ids_list),   # pin to x=0 (left edge)
            y=[float(ind_j+1.0) for (ind_j,vid) in enumerate(selected_vehicles_ids_list)],
            mode="text",
            text=label_string_list,
            textposition="middle right",  # just inside the left edge
            textfont=dict(color="black", size=min(20,actual_approx_bar_height) ),
            showlegend=False,
            hoverinfo="skip",
        ))

        fig.update_layout(
            title="EV Fleet – State of Charge At End Of Simulation",
            yaxis_title="vehicle_id",
            xaxis=dict(
                title="SOC (%)",
                range=[0, 110],  # extra headroom for outside labels
                ticksuffix="%",
            ),
            plot_bgcolor="white",
            bargap=0.3,
        )

        fig.update_yaxes(
            tickmode="array",
            tickvals=[float(ind_j+1.0) for (ind_j,vid) in enumerate(selected_vehicles_ids_list)],
            ticktext=[str(vid) for vid in selected_vehicles_ids_list],
            showgrid=False,
            zeroline=False
        )

        st.plotly_chart(fig, width='stretch', height=fig_height)

    else:
        st.warning("NOTICE: Too many routes to show in a bar-chart. (Must have "+str(MAX_N_VEHICLES_TO_PLOT)+" or fewer routes to show in a bar-chart).  Displaying results in a table instead.")
        st.info("Showing results for "+str(len(selected_vehicles_ids_list))+" routes.")
        justneededcols_aedf = aedf[["itinerary_name", "SOC", "status"]].copy()
        justneededcols_aedf["SOC"] = justneededcols_aedf["SOC"] * 100.0  ### <--- Updating the column to be in percent format.
        justneededcols_aedf = justneededcols_aedf.rename(columns={'itinerary_name': 'vehicle_id',"SOC": "SOC (%)"})
        show_optional_dataframe(
            checkbox_label="Show Table: EV Fleet – State of Charge At End Of Simulation",
            subheader="",
            df=justneededcols_aedf,
            checked=True
        )



    ##############################################
    ## Show OSRM Wrong Map warning if necessary ##
    ##############################################
    if( not WE_HAVE_CORRECT_OSRM_MAP ):
        st.error(WRONG_OSRM_MAP_ERROR_STRING)


    ###############################################
    ## Look at data from SOC-history output file ##
    ###############################################

    # NOTE: The 'agents_SOC_history_data.csv' file has these columns:
    ## CE_class_id,CE_class_name,itinerary_name,cdm_waypoint_id,cdm_location_id,waypoint_type,latitude,longitude,time_sec,distance_so_far_miles,
    ##      distance_just_traveled_miles,soc,charge_event_occured,battery_energy_change_kWh,EVSE_type,itinerary_status

    # Filterning to just the vehicles we want to plot.
    if( len(selected_vehicles_ids_list) < len(vehicle_ids_list) ):
        sochdf_filtered_0 = sochdf[ sochdf["itinerary_name"].isin(set(selected_vehicles_ids_list))]
    else:
        sochdf_filtered_0 = sochdf
    
    ## Collect each itinerary_name into it's own dataframe and make a list.
    each_itinerary_df_list = []
    set_of_all_CE_class_ids = set(sochdf_filtered_0["CE_class_id"].unique())
    for seclassid in set_of_all_CE_class_ids:
        filtered_1_sochdf = sochdf_filtered_0[sochdf_filtered_0["CE_class_id"] == seclassid]
        set_of_all_itinerary_names = set(filtered_1_sochdf["itinerary_name"].unique())
        for itinerary_name in set_of_all_itinerary_names:
            filtered_2_sochdf = filtered_1_sochdf[filtered_1_sochdf["itinerary_name"] == itinerary_name]
            each_itinerary_df_list.append( (str(itinerary_name),filtered_2_sochdf) )
            
            #### BREAK OUT IF WE SURPASS MAX.
            if( len(each_itinerary_df_list) >= MAX_N_VEHICLES_TO_PLOT ):
                break
        #### BREAK OUT IF WE SURPASS MAX.
        if( len(each_itinerary_df_list) >= MAX_N_VEHICLES_TO_PLOT ):
            break

    if( len(selected_vehicles_ids_list) <= MAX_N_VEHICLES_TO_PLOT ):
        st.info("Showing results for "+str(len(each_itinerary_df_list))+" routes.")
    else:
        st.warning("NOTICE: Too many routes to show in a plot. Displaying data for only the first "+str(MAX_N_VEHICLES_TO_PLOT)+" vehicles. Try filtering to specific routes to see plots for those.")
        st.info("Showing results for the first "+str(MAX_N_VEHICLES_TO_PLOT)+" of "+str(len(selected_vehicles_ids_list))+" routes.")
        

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
        xvec = df["distance_so_far_miles"].to_numpy()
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
        title="SOC vs. Distance (miles)",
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

st.info("Note: During dwell periods, these plots only show SOC levels at the arrival "
         "and departure, and in between charge events are approximated by a straight line. "
         "For more detailed power profiles, "
         "run these results in the Power Profile and Cost Analysis section "
         "by pressing the corresponding button below.") 
st.write("")
st.write("")







################################################
## Select a vehicle to show Route details ##
################################################

st.subheader("Route Details")
st.text("Select a vehicle to see the details of the vehicle route.")

vehicle_id_selection_for_full_trips_display = st.selectbox(
    "Vehicle Id Selection:",
    vehicle_ids_list,
    index=0  # default index
)
key_for_trips_results_details_dataframe = "loaded_route_details_for_vehicle_id_"+str(vehicle_id_selection_for_full_trips_display)
if( key_for_trips_results_details_dataframe in st.session_state.pageCDM_session_state ):
    sochdf_converted = st.session_state.pageCDM_session_state[key_for_trips_results_details_dataframe]
else:
    sochdf_filtered = sochdf[ sochdf["itinerary_name"] == vehicle_id_selection_for_full_trips_display ]
    tmp_fleet_vehicles_df =  st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][FLEET_VEHICLES_BASE_NAME]
    tmp_locations_df = st.session_state.pageCDM_session_state["dict_with_uf_dataframes"][LOCATIONS_BASE_NAME]
    sochdf_converted = convert_fleet_route_details_dataframe_to_user_facing_version( sochdf_filtered, tmp_fleet_vehicles_df, tmp_locations_df )
    st.session_state.pageCDM_session_state[key_for_trips_results_details_dataframe] = sochdf_converted

show_optional_dataframe(
    checkbox_label="Show Route Details for Vehicle "+str(vehicle_id_selection_for_full_trips_display),
    subheader="Route Details for Vehicle "+str(vehicle_id_selection_for_full_trips_display),
    df=sochdf_converted,
    checked=False,
    widgetkey="show_route_details_for_specific_vehicle"
)




##############################################
## Show OSRM Wrong Map warning if necessary ##
##############################################
if( not WE_HAVE_CORRECT_OSRM_MAP ):
    st.error(WRONG_OSRM_MAP_ERROR_STRING)






#################
## End buttons ##
#################

st.divider()
st.divider()
st.divider()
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


## --- helper function ---
def zip_folders(folder_path_1: Path, folder_path_2: Path) -> BytesIO:
    zip_buffer = BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for folder_path in [folder_path_1, folder_path_2]:
            # Iterate over all files, which includes files in sub-directories.
            for file_path in folder_path.rglob("*"):
                if file_path.is_file():
                    # Keeps each folder as a top-level folder in the zip
                    arcname = file_path.relative_to(folder_path.parent)
                    zf.write(file_path, arcname)
    zip_buffer.seek(0)
    return zip_buffer


#######################################
### button to download CDM results  ###
#######################################
if( st.button("Prepare Results Data for Download...", key="download_raw_sim_cdm_results_button_01") ):
    ## Zip up the files and then download the data.
    zip_buffer = zip_folders(st.session_state.cdm_outputs_dir, st.session_state.cdm_foricm_outputs_dir)
    timestamp_now = datetime.now().strftime("%Y%m%d%H%M%S")
    _, download_button_col, _ = st.columns((1,5,1))
    with download_button_col:
        st.download_button(
            label="Click here to download simulation results data.",
            data=zip_buffer,
            file_name="calderafleet_route_sim_results_"+timestamp_now+".zip",
            mime="application/zip",
        )







