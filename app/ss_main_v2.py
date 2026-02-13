import streamlit as st
from pathlib import Path
import uuid
import pandas as pd
import tempfile
import os
import zipfile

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

if st.session_state.start_mode == "A":
    st.title("Goodbye!")

elif st.session_state.start_mode == "B":
    
    st.title("Upload Caldera_CDM agent-itineraries inputs (.zip)")

    #######################################################
    # Upload a .zip file containing an "inputs" directory #
    #######################################################
    uploaded_zip = st.file_uploader(
        "Upload a zipped folder called 'inputs'.",
        type="zip"
    )

    if uploaded_zip is not None:

        #################################################################
        # Create the CDM workspace temporary directory ONCE per session #
        #################################################################
        if "cdm_workspace_temp_dir" not in st.session_state:
            st.session_state.cdm_workspace_temp_dir_obj = tempfile.TemporaryDirectory()
            st.session_state.cdm_workspace_temp_dir = st.session_state.cdm_workspace_temp_dir_obj.name
        cdm_workspace_temp_dir = st.session_state.cdm_workspace_temp_dir

        # Save uploaded file to temp directory
        zip_path = os.path.join(cdm_workspace_temp_dir, "uploaded.zip")
        with open(zip_path, "wb") as f:
            f.write(uploaded_zip.getbuffer())

        # Extract zip file
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(cdm_workspace_temp_dir)

        st.success(".zip file extracted successfully!")

        st.write("CDM Workspace Temporary directory location:")
        st.code(cdm_workspace_temp_dir)
        
        # # Show extracted file structure
        # st.subheader("Extracted Files")
        # for path in Path(cdm_workspace_temp_dir).rglob("*"):
        #     st.text(path.relative_to(cdm_workspace_temp_dir))
        
        
        
        ################################################################################
        # Set the paths of the inputs and outputs directories (and create outputs dir) #
        ################################################################################
        
        inputs_dir = str( Path(cdm_workspace_temp_dir) / "inputs" )
        outputs_dir_PathObj = ( Path(cdm_workspace_temp_dir) / "outputs" )
        outputs_dir_PathObj.mkdir(exist_ok=True)
        outputs_dir = str(outputs_dir_PathObj)
        charging_models_dir = str( Path(inputs_dir) / "charging_models" )
        
        
        
        ##############################################
        # Determine the pre-mounted maps data folder #
        # (either mounted in the docker container or #
        # located one level up from the CalderaFleet #
        # directory when in development mode)        #
        ##############################################

        maps_dir_option_1 = "./agent_itins_shared_read_only_data/map_data/vaMapCH"
        maps_dir_option_2 = "../agent_itins_shared_read_only_data/map_data/vaMapCH"
        if os.path.isdir( maps_dir_option_1 ):
            maps_dir = maps_dir_option_1
        elif os.path.isdir( maps_dir_option_2 ):
            maps_dir = maps_dir_option_2
        else:
            maps_dir = maps_dir_option_1
            print("ERROR: Maps dir not found.")
        
        
        ####################################################################
        # Look at all the possible base-names in the maps directory        #
        # and put these as options into a drop-down for the user to select #
        ####################################################################
        
        st.write("Select a map")

        ## Loading all the map options from the maps folder and put here.
        map_options_set = set()
        for fnam in os.listdir(maps_dir):
            full_path = os.path.join(maps_dir, fnam)
            if os.path.isfile(full_path):
                print(fnam)
                base1, ext1 = os.path.splitext(fnam)
                base2, ext2 = os.path.splitext(base1)
                if( ext2 == ".osrm" ):
                    map_options_set.add(base1)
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
                
                st.write("Simulation completed.")


else:
    st.warning("No start mode selected.")
