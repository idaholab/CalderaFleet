import streamlit as st
from pathlib import Path
import uuid
import pandas as pd
import tempfile
import os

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
    ### TODO: Use the tempdir 'cdm_scratch_dir', and let the user upload and set
    ###       all the inputs, outputs, charging_models, etc, files all in
    ###       the 'cdm_scratch_dir', and run CDM from there instead.
    inputs_dir = "./sims/sim_calderafleet_agent_test/inputs"
    outputs_dir = "./sims/sim_calderafleet_agent_test/outputs"
    charging_models_dir = "./sims/sim_calderafleet_agent_test/inputs/charging_models"
    maps_dir_option_1 = "./agent_itins_shared_read_only_data/map_data/vaMapCH"
    maps_dir_option_2 = "../agent_itins_shared_read_only_data/map_data/vaMapCH"
    if os.path.isdir( maps_dir_option_1 ):
        maps_dir = maps_dir_option_1
    elif os.path.isdir( maps_dir_option_2 ):
        maps_dir = maps_dir_option_2
    else:
        maps_dir = maps_dir_option_1
        print("ERROR: Maps dir not found.")
    maps_osrm_file_name = "us-south-latest.osrm"
    title = st.empty()
    title.title("Running Caldera_CDM...")
    run_CDM_test_run( inputs_dir,
                      outputs_dir,
                      charging_models_dir,
                      maps_dir,
                      maps_osrm_file_name )
    title.title("Simulation completed.")

else:
    st.warning("No start mode selected.")
