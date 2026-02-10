import streamlit as st
from pathlib import Path
import uuid
import pandas as pd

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
    st.button(path_A_title, use_container_width=True, on_click=choose, args=("A",), disabled=start_page_disabled_buttons)

with col2:
    st.button(path_B_title, use_container_width=True, on_click=choose, args=("B",), disabled=start_page_disabled_buttons)

if st.session_state.page == "start":
    st.stop()  # don't render the rest until they choose

if st.session_state.start_mode == "A":
    st.title("Running Caldera_CDM...")
    inputs_dir = "./extern/Caldera_CDM/sims/sim_calderafleet_agent_test/inputs"
    outputs_dir = "./extern/Caldera_CDM/sims/sim_calderafleet_agent_test/outputs"
    charging_models_dir = "./extern/Caldera_CDM/sims/sim_calderafleet_agent_test/inputs/charging_models"
    run_CDM_test_run( inputs_dir,
                      outputs_dir,
                      charging_models_dir )

elif st.session_state.start_mode == "B":
    st.title("Goodbye!")

else:
    st.warning("No start mode selected.")
