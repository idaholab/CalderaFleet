from __future__ import annotations

from pathlib import Path
import tempfile

import pandas as pd
import streamlit as st
import os
import shutil
import numpy
import base64
from datetime import datetime, timedelta

DEBUG_MODE = False

SCRIPT_DIR = Path(__file__).resolve().parent
#LOGO_PATH = SCRIPT_DIR.parent / "assets" / "CALDERACDM_Logo_Horz.jpg"
LOGO_PATH = SCRIPT_DIR.parent / "assets" / "INL-Logo_Centered-Blue.png"


# Calculate distance using the Haversine Formula
# Special thanks to https://community.esri.com/t5/coordinate-reference-systems-blog/distance-on-a-sphere-the-haversine-formula/ba-p/902128
# Returns value in miles.
def arcDistanceOnEarthSphere( lon1, lat1, lon2, lat2 ):
    # NOTE: lon1, lat1, lon2, lat2 coordinates in decimal degrees (e.g. 2.89078, 12.79797)
    R = 6371000  # radius of Earth in meters
    phi_1 = numpy.deg2rad(lat1)
    phi_2 = numpy.deg2rad(lat2)
    delta_phi = numpy.deg2rad(lat2 - lat1)
    delta_lambda = numpy.deg2rad(lon2 - lon1)
    a = numpy.sin(delta_phi / 2.0)**2 + numpy.cos(phi_1) * numpy.cos(phi_2) * numpy.sin(delta_lambda / 2.0)**2
    c = 2 * numpy.arctan2( numpy.sqrt(a), numpy.sqrt(1 - a) )
    meters = R * c  # output distance in meters
    miles = meters*100/2.54/12/5280
    return miles


# --- helper function ---
def first_monday_morning_before(dt):
    # Find how many days since last Monday
    days_since_monday = dt.weekday() % 7
    last_monday = dt - timedelta(days=days_since_monday)
    monday_morning = last_monday.replace(hour=0, minute=0, second=0, microsecond=0)
    # If dt is earlier than Monday morning, go back one more week
    if monday_morning > dt:
        monday_morning -= timedelta(days=7)
    return monday_morning


def inject_button_styles() -> None:
    st.markdown(
        """
        <style>

        div.stButton > button {
            width: 100%;
            height: 80px;
            font-size: 18px;
            font-weight: 600;
            border-radius: 12px;
            border: 2px solid #00AEEF;
            background-color: white;
            color: #111827;
            transition: all 0.2s ease-in-out;
        }

        div.stButton > button:hover {
            background-color: #00AEEF;
            color: white;
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(0, 174, 239, 0.35);
        }

        div.stButton > button:focus {
            outline: none;
            box-shadow: 0 0 0 3px rgba(0, 174, 239, 0.35);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def set_initial_global_variables_in_session_state():
    #######################################
    # Create the workspace work directories
    #######################################
    if "workspace_temp_dir" not in st.session_state:
        st.session_state.workspace_temp_dir = Path(tempfile.TemporaryDirectory().name)
    if "icm_run_dir" not in st.session_state:
        st.session_state.icm_run_dir = st.session_state.workspace_temp_dir / "icm"
        st.session_state.icm_run_dir.mkdir(parents=True, exist_ok=True)
    if "cdm_run_dir" not in st.session_state:
        st.session_state.cdm_run_dir = st.session_state.workspace_temp_dir / "cdm"
        st.session_state.cdm_run_dir.mkdir(parents=True, exist_ok=True)
    if "cdm_inputs_uf_dir" not in st.session_state:
        st.session_state.cdm_inputs_uf_dir = st.session_state.workspace_temp_dir / "cdm" / "inputs_uf"
        st.session_state.cdm_inputs_uf_dir.mkdir(parents=True, exist_ok=True)
    if "cdm_inputs_simplecsv_dir" not in st.session_state:
        st.session_state.cdm_inputs_simplecsv_dir = st.session_state.workspace_temp_dir / "cdm" / "inputs_simplecsv"
        st.session_state.cdm_inputs_simplecsv_dir.mkdir(parents=True, exist_ok=True)
    if "cdm_inputs_dir" not in st.session_state:
        st.session_state.cdm_inputs_dir = st.session_state.workspace_temp_dir / "cdm" / "inputs"
        st.session_state.cdm_inputs_dir.mkdir(parents=True, exist_ok=True)
    if "cdm_outputs_dir" not in st.session_state:
        st.session_state.cdm_outputs_dir = st.session_state.workspace_temp_dir / "cdm" / "outputs_cdm"
        st.session_state.cdm_outputs_dir.mkdir(parents=True, exist_ok=True)
    if "cdm_foricm_outputs_dir" not in st.session_state:
        st.session_state.cdm_foricm_outputs_dir = st.session_state.workspace_temp_dir / "cdm" / "outputs_prepared_for_icm"
        st.session_state.cdm_foricm_outputs_dir.mkdir(parents=True, exist_ok=True)
    if( "pageICM_session_state" not in st.session_state ):
        st.session_state.pageICM_session_state = dict()
    if( "pageCDM_session_state" not in st.session_state ):
        st.session_state.pageCDM_session_state = dict()
    if( "pageMAPS_session_state" not in st.session_state ):
        st.session_state.pageMAPS_session_state = dict()
    if( "workflows" not in st.session_state ):
        st.session_state.workflows = [
            {
                "key": "osrm_map_load",
                "title": "Load OSRM Map",
                "description": "Load the map required to do the fleet route analysis.",
                "target_page": "pages/0_load_OSRM_maps_workflow.py",
                "enabled": True,
            },
            {
                "key": "cdm_analysis",
                "title": "Fleet Route Viability Analysis",
                "description": "Evaluate the viability of a fleet of vehicles traveling pre-" \
                               "determined routes, determine whether routes are " \
                               "completed successfully, and identify required changes to " \
                               "vehicle specifications or battery charging plans.",
                "target_page": "pages/1_load_fleet_route_analysis_workflow.py",
                "enabled": True,
            },
            {
                "key": "icm_analysis",
                "title": "Station Power Demand Profile and Energy Cost Analysis",
                "description": "Evaluate the power demand profile from a set of charge events, " \
                               "the associated electricity costs, and the effectiveness of " \
                               "smart-charge management strategies.",
                "target_page": "pages/2_load_profile_energy_cost_workflow.py",
                "enabled": True,
            }
        ]
        st.session_state.workflows_dict = {}
        for workflow in st.session_state.workflows:
            st.session_state.workflows_dict[workflow["key"]] = workflow
    #####
    #####
    #####
    #####
    if( "maps_dir" not in st.session_state ):
        maps_dir_option_1 = "./mounted_maps_data_directory"
        maps_dir_option_2 = "../agent_itins_shared_read_only_data/map_data/vaMapCH"
        if os.path.isdir( maps_dir_option_1 ):
            st.session_state.maps_dir = Path(maps_dir_option_1)
        elif os.path.isdir( maps_dir_option_2 ):
            st.session_state.maps_dir = Path(maps_dir_option_2)
        else:
            st.session_state.maps_dir = Path(maps_dir_option_1)
            print("ERROR: 'maps_dir' not found. It should be mounted in the docker container or be in the right spot for debugging.")
            st.caption("ERROR: 'maps_dir' not found. It should be mounted in the docker container or be in the right spot for debugging.")

def render_logo(logo_path: Path) -> None:
    
    #col1, col2, col3 = st.columns((1, 4, 1))
    #with col2:
    #    st.image(str(logo_path))
    
    # Read the image and embed it
    with open(logo_path, "rb") as f:
        logo = base64.b64encode(f.read()).decode()

    st.markdown(
        f"""
        <div style="
            display: flex;
            align-items: center;
            gap: 20px;
            margin-bottom: 15px;
        ">
            <img src="data:image/png;base64,{logo}"
                 style="width:clamp(96px, 10vw, 192px);
                        height:clamp(96px, 10vw, 192px);">
            <div style="
                font-size:clamp(3.5rem, 5.5vw, 7.4rem);
                font-weight:700;
                font-variant:small-caps;
            ">
                CalderaFleet
            </div>
        </div>
        <hr>
        """,
        unsafe_allow_html=True,
    )

def render_footer() -> None:
    st.divider()
    left, right = st.columns(2)
    with left:
        st.markdown(
            '<div style="text-align: right;">© 2026 Idaho National Laboratory &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;|</div>',
            unsafe_allow_html=True,
        )
    with right:
        st.page_link("pages/3_contact.py", label="Contact")
    

def persist_upload(uploaded_file, run_dir: Path) -> Path:
    run_dir = Path(run_dir)
    safe_name = Path(uploaded_file.name).name
    dest = run_dir / safe_name
    dest.write_bytes(uploaded_file.getbuffer())
    return dest


def upload_csv_section(
    title: str,
    label: str,
    help_text: str,
    run_dir: Path,
    uploaded_label_prefix: str,
    key: str | None = None,
) -> Path:
    st.title(title)
    uploaded = st.file_uploader(
        label,
        type="csv",
        accept_multiple_files=False,
        help=help_text,
        label_visibility="visible",
        key=key,
    )

    if uploaded is None:
        st.info("Upload a CSV to continue.")
        st.stop()

    csv_path = persist_upload(uploaded, run_dir)
    #st.write(f"{uploaded_label_prefix} Data Uploaded to : {csv_path}")
    return csv_path


def upload_excel_workbook_section(
    title: str,
    label: str,
    help_text: str,
    key: str | None = None,
    caption_text: str | None = None,
    label_visibility: str = "visible",
) -> tuple[str, list[str], dict[str, pd.DataFrame]]:
    if title:
        st.title(title)
    if caption_text:
        st.caption(caption_text)
    uploaded = st.file_uploader(
        label,
        type=["xlsx"],
        accept_multiple_files=False,
        help=help_text,
        label_visibility=label_visibility,
        key=key,
    )

    if uploaded is None:
        st.info("Upload an Excel workbook to continue.")
        st.stop()

    uploaded.seek(0)
    workbook = pd.ExcelFile(uploaded)
    sheets = {sheet_name: workbook.parse(sheet_name) for sheet_name in workbook.sheet_names}
    return uploaded.name, workbook.sheet_names, sheets


def load_csv(csv_path: Path) -> pd.DataFrame:
    return pd.read_csv(csv_path)


def file_copy_with_checks( src_path, dst_path ):
    if( src_path != dst_path ):
        shutil.copy(src_path, dst_path)


def show_optional_dataframe(
    checkbox_label: str,
    subheader: str,
    df: pd.DataFrame,
    checked=False,
    widgetkey="",
    optional_info_message=""
) -> None:
    if( widgetkey == "" ):
        if st.checkbox(checkbox_label,value=checked):
            st.subheader(subheader)
            if( optional_info_message != "" ):
                st.info(optional_info_message)
            st.write(df)
    else:
        if st.checkbox(checkbox_label,value=checked,key=widgetkey):
            st.subheader(subheader)
            if( optional_info_message != "" ):
                st.info(optional_info_message)
            st.write(df)




def get_station_id_string_with_location_description(
    station_id: int,
    stationid_to_locationid_map = None,
    stationid_to_stationtype_map = None,
    locationid_to_shortdesc_map = None,
    locationid_to_longdesc_map = None,
) -> str:
    item_str = "Station Id " + str(station_id)
    if( stationid_to_stationtype_map is not None ):
        item_str += " ("+stationid_to_stationtype_map[int(station_id)]+")"
    if( stationid_to_locationid_map is not None ):
        loc_id = stationid_to_locationid_map[int(station_id)]
        item_str += " at Location "+str(loc_id)
        if( locationid_to_shortdesc_map is not None ):
            shortdesc = locationid_to_shortdesc_map[int(loc_id)]
            item_str += " ("+shortdesc+")"
    return item_str




def render_station_selector(
    station_configuration_data: pd.DataFrame,
    page_session_state: dict,
    session_key: str = "selected_station_id",
    stationid_to_locationid_map = None,
    stationid_to_stationtype_map = None,
    locationid_to_shortdesc_map = None,
    locationid_to_longdesc_map = None,
) -> tuple[list[int], int | None]:
    unique_station_ids = sorted(station_configuration_data["station_id"].unique().tolist())
    if not unique_station_ids:
        raise ValueError("Station configuration data must contain at least one station_id.")
    
    formatted_unique_station_ids = []
    for sid in unique_station_ids:
        item_str = get_station_id_string_with_location_description(
                                    sid,
                                    stationid_to_locationid_map,
                                    stationid_to_stationtype_map,
                                    locationid_to_shortdesc_map,
                                    locationid_to_longdesc_map )
        formatted_unique_station_ids.append(item_str)
    
    previous_station_id = page_session_state.get(session_key)
    selected_station_index = None
    if previous_station_id in unique_station_ids:
        selected_station_index = unique_station_ids.index(previous_station_id)

    st.subheader("Select Station")
    selected_station_id_selection_string = st.selectbox(
        "Station Id",
        options=formatted_unique_station_ids,
        index=selected_station_index,
        placeholder="Select a station",
        help="Station Ids are loaded from the validated Station_Configuration sheet.",
    )
    if( selected_station_id_selection_string == None ):
        selected_station_id = None
    else:
        selected_station_id = unique_station_ids[ formatted_unique_station_ids.index(selected_station_id_selection_string) ]
    page_session_state[session_key] = selected_station_id
    return unique_station_ids, selected_station_id


######
######
######
######
def generate_user_available_maps_set( maps_dir ):
    map_options_set = set()
    full_path_map_options_set = set()
    for fnam in os.listdir(maps_dir):
        full_path = os.path.join(maps_dir, fnam)
        if os.path.isfile(full_path):
            #print(fnam)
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
def generate_user_available_osm_pbf_set( maps_dir ):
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
