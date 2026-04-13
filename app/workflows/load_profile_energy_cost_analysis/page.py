import streamlit as st
from pathlib import Path
import sys
import tempfile
import uuid
import pandas as pd
import altair as alt
import plotly.graph_objects as go
import shutil
import os
import numpy
#import matplotlib.pyplot as plt

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.workflows.load_profile_energy_cost_analysis.icm import run_icm_sim
from app.workflows.load_profile_energy_cost_analysis.validation import (
    validate_charger_types_dataframe,
    validate_dwell_events_dataframe,
    validate_ev_types_dataframe,
    validate_icm_workbook_sheet_names,
    validate_station_configuration_dataframe,
)
from app.ui_helpers import (
    set_initial_global_variables_in_session_state,
    inject_button_styles,
    load_csv,
    render_logo,
    show_optional_dataframe,
    upload_excel_workbook_section,
    file_copy_with_checks,
)

from app.workflows.load_profile_energy_cost_analysis.bess import run_bess_sim
from app.workflows.load_profile_energy_cost_analysis.cost_functions import (
    calculate_electricity_price,
)

LOGO_PATH = PROJECT_ROOT / "assets" / "CALDERACDM_Logo_Horz.jpg"

st.set_page_config(
    page_title="CalderaFleet",
    page_icon=LOGO_PATH,
    layout="wide",
    initial_sidebar_state="expanded",
)

set_initial_global_variables_in_session_state()

if "ICM_input_files_source_mode" not in st.session_state.pageICM_session_state:
    st.session_state.pageICM_session_state["ICM_input_files_source_mode"] = "SELECT_ICM_UPLOAD_SOURCE_START"

inject_button_styles()
render_logo(LOGO_PATH)

def start_over():
    keys_that_persist = set([])
    for key in list(st.session_state.pageICM_session_state.keys()):
        if( not (key in keys_that_persist) ):
            del st.session_state.pageICM_session_state[key]

home_col, startover_col, _ = st.columns((1, 1, 5))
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
    if( st.button("🔄 Start Over", on_click=start_over, key="start_over_03") ):
        st.rerun()



if( "icm_inputs_dir" not in st.session_state.pageICM_session_state ):
    st.session_state.pageICM_session_state["icm_inputs_dir"] = ( st.session_state.icm_run_dir / "inputs" )
    st.session_state.pageICM_session_state["icm_inputs_dir"].mkdir(parents=True, exist_ok=True)
icm_inputs_dir = st.session_state.pageICM_session_state["icm_inputs_dir"]


st.title("Station Power Demand Profile and Energy Cost Analysis")
st.text("Follow instructions in the sidebar on the left to begin.")
main_status_placeholder = st.empty()
with st.sidebar:
    
    ### FOR DEBUGGING vvvvv
    st.divider()
    st.text("Temp dir:   "+str(st.session_state.workspace_temp_dir))
    st.divider()
    ### FOR DEBUGGING ^^^^^
    
    st.header("Input Upload")
    st.caption("Upload required files and validate before configuring strategies.")
    
    # Choose whether to upload workbook inputs from disk or from User Files List
    st.header("Where do you want to get the input files from?")
    col_left, col_right = st.columns(2)
    
    def choose_where_to_get_icm_input_files_from(mode: str):
        st.session_state.pageICM_session_state["ICM_input_files_source_mode"] = mode
    with col_left:
        st.button(
            "Upload",
            use_container_width=True,
            on_click=choose_where_to_get_icm_input_files_from,
            args=("UPLOAD",),
            disabled=False)
    with col_right:
        st.button(
            "Select from simulation output",
            use_container_width=True,
            on_click=choose_where_to_get_icm_input_files_from,
            args=("USER_FILES",),
            disabled=False)
    
    if st.session_state.pageICM_session_state["ICM_input_files_source_mode"] == "SELECT_ICM_UPLOAD_SOURCE_START":
        st.stop()  # don't render the rest until they choose
    
    elif( st.session_state.pageICM_session_state["ICM_input_files_source_mode"] == "UPLOAD" ):

        workbook_filename, workbook_sheet_names, workbook_sheets = upload_excel_workbook_section(
            title="ICM input workbook",
            label="Upload Excel workbook (.xlsx)",
            help_text=(
                "Workbook sheets must be ordered as Electric_Vehicle_Types, "
                "Charger_Types, Station_Configuration, and Dwell_Events."
            ),
            key="icm_input_workbook_upload",
        )
        st.session_state.pageICM_session_state["icm_input_workbook"] = {
            "filename": workbook_filename,
            "sheet_names": workbook_sheet_names,
            "sheets": workbook_sheets,
        }
        st.caption(
            "Uploaded workbook: "
            f"{st.session_state.pageICM_session_state['icm_input_workbook']['filename']}"
        )
    
    elif( st.session_state.pageICM_session_state["ICM_input_files_source_mode"] == "USER_FILES" ):
        st.header("Select ICM input files from User Files")
        
        ## The directories where the CDM outputs 
        cdm_foricm_outputs_dir = st.session_state.cdm_foricm_outputs_dir
        
        ## --- helper function ---
        def generate_CE_ICM_list():
            full_path_ce_icm_options_set = set()
            for check_in_dir in [icm_inputs_dir,cdm_foricm_outputs_dir]:
                if os.path.exists(check_in_dir):
                    for fnam in os.listdir(check_in_dir):
                        full_path = os.path.join(check_in_dir, fnam)
                        if os.path.isfile(full_path):
                            if( fnam.startswith("Dwell_Events") and fnam[-4:] == ".csv" ):
                                full_path_ce_icm_options_set.add( ( full_path, full_path.removeprefix(str(st.session_state.workspace_temp_dir)) ) )
            full_path_ce_icm_options_list = list(full_path_ce_icm_options_set)
            full_path_ce_icm_options_list.sort()
            return full_path_ce_icm_options_list
        ## --- helper function ---
        def generate_SE_ICM_list():
            full_path_se_icm_options_set = set()
            for check_in_dir in [icm_inputs_dir,cdm_foricm_outputs_dir]:
                if os.path.exists(check_in_dir):
                    for fnam in os.listdir(check_in_dir):
                        full_path = os.path.join(check_in_dir, fnam)
                        if os.path.isfile(full_path):
                            if( fnam.startswith("Station_Configuration") and fnam[-4:] == ".csv" ):
                                full_path_se_icm_options_set.add( ( full_path, full_path.removeprefix(str(st.session_state.workspace_temp_dir)) ) )
            full_path_se_icm_options_list = list(full_path_se_icm_options_set)
            full_path_se_icm_options_list.sort()
            return full_path_se_icm_options_list
        ## --- helper function ---
        def generate_EV_inputs_options_list():
            full_path_EVinputs_options_set = set()
            for check_in_dir in [icm_inputs_dir,cdm_foricm_outputs_dir]:
                if os.path.exists(check_in_dir):
                    for fnam in os.listdir(check_in_dir):
                        full_path = os.path.join(check_in_dir, fnam)
                        if os.path.isfile(full_path):
                            if( fnam == "Electric_Vehicle_Types.csv" ):
                                full_path_EVinputs_options_set.add( ( full_path, full_path.removeprefix(str(st.session_state.workspace_temp_dir)) ) )
            full_path_EVinputs_options_list = list(full_path_EVinputs_options_set)
            full_path_EVinputs_options_list.sort()
            return full_path_EVinputs_options_list
        ## --- helper function ---
        def generate_EVSE_inputs_options_list():
            full_path_EVSEinputs_options_set = set()
            for check_in_dir in [icm_inputs_dir,cdm_foricm_outputs_dir]:
                if os.path.exists(check_in_dir):
                    for fnam in os.listdir(check_in_dir):
                        full_path = os.path.join(check_in_dir, fnam)
                        if os.path.isfile(full_path):
                            if( fnam == "Charger_Types.csv" ):
                                full_path_EVSEinputs_options_set.add( ( full_path, full_path.removeprefix(str(st.session_state.workspace_temp_dir)) ) )
            full_path_EVSEinputs_options_list = list(full_path_EVSEinputs_options_set)
            full_path_EVSEinputs_options_list.sort()
            return full_path_EVSEinputs_options_list
        
        # We initially get a list of pairs of [(full_path,short_name),..,..]
        CE_ICM_options_PAIRS_list = generate_CE_ICM_list()
        SE_ICM_options_PAIRS_list = generate_SE_ICM_list()
        EV_inputs_options_PAIRS_list = generate_EV_inputs_options_list()
        EVSE_inputs_options_PAIRS_list =generate_EVSE_inputs_options_list()
        
        # unpack the full path lists
        CE_ICM_options_FULLPATH_list = [ x[0] for x in CE_ICM_options_PAIRS_list ]
        SE_ICM_options_FULLPATH_list = [ x[0] for x in SE_ICM_options_PAIRS_list ]
        EV_inputs_options_FULLPATH_list = [ x[0] for x in EV_inputs_options_PAIRS_list ]
        EVSE_inputs_options_FULLPATH_list = [ x[0] for x in EVSE_inputs_options_PAIRS_list ]
        # unpack the short name lists
        CE_ICM_options_SHORTNAME_list = [ x[1] for x in CE_ICM_options_PAIRS_list ]
        SE_ICM_options_SHORTNAME_list = [ x[1] for x in SE_ICM_options_PAIRS_list ]
        EV_inputs_options_SHORTNAME_list = [ x[1] for x in EV_inputs_options_PAIRS_list ]
        EVSE_inputs_options_SHORTNAME_list = [ x[1] for x in EVSE_inputs_options_PAIRS_list ]
        
        ## Making a selection box for the user to select the CE_ICM.csv from the CDM's outputs.
        src_CE_ICM_csv_SHORT_file_path = st.selectbox(
            "Select a Dwell_Events.csv file",
            CE_ICM_options_SHORTNAME_list,
            index=0  # default index
        )
        
        ## Making a selection box for the user to select the SE_ICM.csv from the CDM's outputs.
        src_SE_ICM_csv_SHORT_file_path = st.selectbox(
            "Select a Station_Configuration.csv file",
            SE_ICM_options_SHORTNAME_list,
            index=0  # default index
        )
        
        ## Making a selection box for the user to select the SE_ICM.csv from the CDM's outputs.
        src_EVinputs_csv_SHORT_file_path = st.selectbox(
            "Select an Electric_Vehicle_Types.csv file",
            EV_inputs_options_SHORTNAME_list,
            index=0  # default index
        )
        
        ## Making a selection box for the user to select the SE_ICM.csv from the CDM's outputs.
        src_EVSEinputs_csv_SHORT_file_path = st.selectbox(
            "Select an Charger_Types.csv file",
            EVSE_inputs_options_SHORTNAME_list,
            index=0  # default index
        )
        
        ## Get the full path from the short name.
        if( len(CE_ICM_options_FULLPATH_list) > 0 and \
            len(SE_ICM_options_FULLPATH_list) > 0 and \
            len(EV_inputs_options_FULLPATH_list) > 0 and \
            len(EVSE_inputs_options_FULLPATH_list) > 0 ):
            src_CE_ICM_csv_file_path = CE_ICM_options_FULLPATH_list[ CE_ICM_options_SHORTNAME_list.index(src_CE_ICM_csv_SHORT_file_path) ]
            src_SE_ICM_csv_file_path = SE_ICM_options_FULLPATH_list[ SE_ICM_options_SHORTNAME_list.index(src_SE_ICM_csv_SHORT_file_path) ]
            src_EVinputs_csv_file_path = EV_inputs_options_FULLPATH_list[ EV_inputs_options_SHORTNAME_list.index(src_EVinputs_csv_SHORT_file_path) ]
            src_EVSEinputs_csv_file_path = EVSE_inputs_options_FULLPATH_list[ EVSE_inputs_options_SHORTNAME_list.index(src_EVSEinputs_csv_SHORT_file_path) ]
        else:
            src_CE_ICM_csv_file_path = None
            src_SE_ICM_csv_file_path = None
            src_EVinputs_csv_file_path = None
            src_EVSEinputs_csv_file_path = None
        
        if( src_CE_ICM_csv_file_path == None or \
            src_SE_ICM_csv_file_path == None or \
            src_EVinputs_csv_file_path == None or \
            src_EVSEinputs_csv_file_path == None ):
            st.text("No files to select.")
            def select_go_back():
                st.session_state.pageICM_session_state["ICM_input_files_source_mode"] = "SELECT_ICM_UPLOAD_SOURCE_START"
            if( st.button("Go back", on_click=select_go_back) ):
                st.rerun()
            st.stop()
        
        dst_SE_ICM_csv_file_path = os.path.join( icm_inputs_dir, Path(src_SE_ICM_csv_file_path).name )
        dst_CE_ICM_csv_file_path = os.path.join( icm_inputs_dir, Path(src_CE_ICM_csv_file_path).name )
        dst_EVinputs_csv_file_path = os.path.join( icm_inputs_dir, Path(src_EVinputs_csv_file_path).name )
        dst_EVSEinputs_csv_file_path = os.path.join( icm_inputs_dir, Path(src_EVSEinputs_csv_file_path).name )
        
        ## The button to acknowledge selection.
        def select_icm_input_files_choose():
            file_copy_with_checks(src_CE_ICM_csv_file_path, dst_CE_ICM_csv_file_path)
            file_copy_with_checks(src_SE_ICM_csv_file_path, dst_SE_ICM_csv_file_path)
            file_copy_with_checks(src_EVinputs_csv_file_path, dst_EVinputs_csv_file_path)
            file_copy_with_checks(src_EVSEinputs_csv_file_path, dst_EVSEinputs_csv_file_path)
            st.session_state.pageICM_session_state["icm_input_CE_ICM_file_path"] = Path(dst_CE_ICM_csv_file_path)
            st.session_state.pageICM_session_state["icm_input_SE_ICM_file_path"] = Path(dst_SE_ICM_csv_file_path)
            st.session_state.pageICM_session_state["icm_input_EVinputs_file_path"] = Path(dst_EVinputs_csv_file_path)
            st.session_state.pageICM_session_state["icm_input_EVSEinputs_file_path"] = Path(dst_EVSEinputs_csv_file_path)
        if( st.button("Select ICM input files", on_click=select_icm_input_files_choose) ):
            pass
        
        if( "icm_input_SE_ICM_file_path" in st.session_state.pageICM_session_state and \
            "icm_input_CE_ICM_file_path" in st.session_state.pageICM_session_state and \
            "icm_input_EVinputs_file_path" in st.session_state.pageICM_session_state and \
            "icm_input_EVSEinputs_file_path" in st.session_state.pageICM_session_state ):
            
            dwell_events_uploaded_path = st.session_state.pageICM_session_state["icm_input_CE_ICM_file_path"]
            station_configuration_uploaded_path = st.session_state.pageICM_session_state["icm_input_SE_ICM_file_path"]
            electric_vehicle_types_uploaded_path = st.session_state.pageICM_session_state["icm_input_EVinputs_file_path"]
            charger_types_uploaded_path = st.session_state.pageICM_session_state["icm_input_EVSEinputs_file_path"]
        else:
            st.stop()
        

    data_load_state = st.text("Validating Data")
    try:
        if st.session_state.pageICM_session_state["ICM_input_files_source_mode"] == "UPLOAD":
            workbook_data = st.session_state.pageICM_session_state["icm_input_workbook"]
            workbook_sheet_names = workbook_data["sheet_names"]
            workbook_sheets = workbook_data["sheets"]
            validate_icm_workbook_sheet_names(workbook_sheet_names)

            ev_types_data = workbook_sheets["Electric_Vehicle_Types"]
            charger_types_data = workbook_sheets["Charger_Types"]
            station_configuration_data = workbook_sheets["Station_Configuration"]
            dwell_events_data = workbook_sheets["Dwell_Events"]

            electric_vehicle_types_uploaded_path = Path("Electric_Vehicle_Types.csv")
            charger_types_uploaded_path = Path("Charger_Types.csv")
            station_configuration_uploaded_path = Path("Station_Configuration.csv")
            dwell_events_uploaded_path = Path("Dwell_Events.csv")
        else:
            dwell_events_data = load_csv(dwell_events_uploaded_path)
            station_configuration_data = load_csv(station_configuration_uploaded_path)
            ev_types_data = load_csv(electric_vehicle_types_uploaded_path)
            charger_types_data = load_csv(charger_types_uploaded_path)
        
        ev_types_data = validate_ev_types_dataframe(
            ev_types_data,
            csv_path=electric_vehicle_types_uploaded_path,
        )
        charger_types_data = validate_charger_types_dataframe(
            charger_types_data,
            csv_path=charger_types_uploaded_path,
        )
        allowed_charger_types = charger_types_data["EVSE_type"]
        station_configuration_data = validate_station_configuration_dataframe(
            station_configuration_data,
            csv_path=station_configuration_uploaded_path,
            allowed_charger_types=allowed_charger_types,
        )
        dwell_events_data = validate_dwell_events_dataframe(
            dwell_events_data,
            csv_path=dwell_events_uploaded_path,
            allowed_charger_ids=station_configuration_data["charger_id"],
            allowed_ev_types=ev_types_data["EV_type"],
        )
        #if st.session_state.pageICM_session_state["ICM_input_files_source_mode"] == "UPLOAD":
        #    station_configuration_data.to_csv(icm_inputs_dir / "SE_ICM.csv", index=False)
        #    dwell_events_data.to_csv(icm_inputs_dir / "Dwell_Events.csv", index=False)
        #    ev_types_data.to_csv(icm_inputs_dir / "EV_inputs.csv", index=False)
        #    charger_types_data.to_csv(icm_inputs_dir / "EVSE_inputs.csv", index=False)

    except Exception as exc:
        main_status_placeholder.error(f"Validation failed: {exc}")
        st.stop()

    # Done loading data
    data_load_state.write("Data Validation Successful !!!")
    st.divider()




#############################################
### Determine the number of days of the   ###
### simulation based on dwell_events_data ###
#############################################
min_start_time_hrs = dwell_events_data["dwell_start_time_hrs"].to_numpy().min()
max_end_time_hrs = dwell_events_data["dwell_end_time_hrs"].to_numpy().max()
approx_sim_n_days = int( numpy.ceil( (max_end_time_hrs - min_start_time_hrs)/24.0 ) )




with st.sidebar:
    
    st.subheader("Select Number of Days to Simulate")
    
    simulation_length_days = int(st.number_input(
        "Simulation length (number of days)",
        min_value=1,
        value=approx_sim_n_days,
        step=1
    ))
    
    # Button for the user to acknowledge that the above selection is complete
    if( "simulation_length_days_selected" not in st.session_state.pageICM_session_state or \
        (not st.session_state.pageICM_session_state["simulation_length_days_selected"])
    ):
        if st.button("Verify Selection"):
            st.session_state.pageICM_session_state["simulation_length_days_selected"] = True
        else:
            st.session_state.pageICM_session_state["simulation_length_days_selected"] = False
        if( not st.session_state.pageICM_session_state["simulation_length_days_selected"] ):
            st.stop() 



st.success("Data loaded and validated.")
st.caption(
    f"Station Configurations: {len(station_configuration_data):,} rows | "
    f"Dwell Events: {len(dwell_events_data):,} rows"
)

show_optional_dataframe(
    checkbox_label="Show Station Configuration Data",
    subheader="Raw station configuration data",
    df=station_configuration_data,
)

show_optional_dataframe(
    checkbox_label="Show Dwell Events Data",
    subheader="Raw dwell events data",
    df=dwell_events_data,
)

with st.sidebar:

    st.subheader("Select Cost Structure")
    st.caption("Choose pricing model, then provide required rates.")

    flat_price_str = "Flat price"
    TOU_price_str = "Time-of-use pricing"
    demand_charge_price_str = "Demand charge pricing"

    cost_structure = st.radio(
        "What is your cost structure?",
        [flat_price_str, TOU_price_str, demand_charge_price_str],
        index=0,
        horizontal=True,
    )

    config = {}
    if cost_structure == flat_price_str:
        config[flat_price_str] = {}

        with st.expander("Flat price inputs", expanded=True):
            flat_price = st.number_input(
                "Electricity Price ($/kWh)",
                min_value=0.0,
                value=0.15,
                step=0.01
            )
            config[flat_price_str]["flat_price"] = flat_price

    elif cost_structure == TOU_price_str:
        config[TOU_price_str] = {}

        with st.expander("Time-of-use pricing inputs", expanded=True):

            peak_price = st.number_input(
                "Peak price ($/kWh)",
                min_value=0.0,
                value=0.30,
                step=0.01
            )

            offpeak_price = st.number_input(
                "Off-peak price ($/kWh)",
                min_value=0.0,
                value=0.12,
                step=0.01
            )

        config[TOU_price_str]["peak_price"] = peak_price
        config[TOU_price_str]["offpeak_price"] = offpeak_price

    elif cost_structure == demand_charge_price_str:
        config[demand_charge_price_str] = {}

        with st.expander("Demand charge inputs", expanded=True):
            energy_price = st.number_input(
                "Energy price ($/kWh)",
                min_value=0.0,
                value=0.15,
                step=0.01
            )
            capacity_price = st.number_input(
                "Capacity price ($/kW)",
                min_value=0.0,
                value=10.0,
                step=0.5
            )
        config[demand_charge_price_str]["energy_price"] = energy_price
        config[demand_charge_price_str]["capacity_price"] = capacity_price

    st.divider()
    st.subheader("Select Charging Strategy")
    st.caption("Pick one or more strategies to compare under the selected cost structure.")

    uncontrolled_str = "Uncontrolled"
    TOU_imm_str = "Time of Use Immediate"
    TOU_rand_str = "Time of Use Random"
    rand_start_str = "Random Start"
    peak_shave_BES_str = "Peak Shave With BES"

    recommended_scenarios_by_cost_structure = {
        flat_price_str: [uncontrolled_str],
        TOU_price_str: [uncontrolled_str, TOU_imm_str, TOU_rand_str],
        demand_charge_price_str: [uncontrolled_str, rand_start_str, peak_shave_BES_str],
    }

    scenarios = st.multiselect(
        "What charging strategies do you want to include?",
        [uncontrolled_str, TOU_imm_str, TOU_rand_str, rand_start_str, peak_shave_BES_str],
        default=recommended_scenarios_by_cost_structure[cost_structure],
    )

    if cost_structure == TOU_price_str or TOU_rand_str in scenarios or TOU_imm_str in scenarios:

        config["TOU_window_inputs"] = {}
        
        with st.expander("Time-of-use window inputs", expanded=True):

            peak_wraps_midnight = st.checkbox("Peak TOU period crosses midnight", value=False)

            label = (
                "Peak (higher-cost) window (hour of day)"
                if not peak_wraps_midnight
                else "Off-peak (lower-cost) window (hour of day)"
            )
            
            ## Making sure we remember the current selection of the window start and end.
            if( "TOU_win_start" not in st.session_state.pageICM_session_state and \
                "TOU_win_end" not in st.session_state.pageICM_session_state ):
                st.session_state.pageICM_session_state["TOU_win_start"] = 10
                st.session_state.pageICM_session_state["TOU_win_end"] = 19
            w0 = st.session_state.pageICM_session_state["TOU_win_start"]
            w1 = st.session_state.pageICM_session_state["TOU_win_end"]
            win_start, win_end = st.slider(
                label,
                0, 24,
                value=(w0, w1),
                step=1,
                key="TOU_window_slider",
            )
            
            
            if not peak_wraps_midnight:
                st.caption(f"Peak pricing from {win_start}:00 to {win_end}:00")
            else:
                st.caption(
                    f"Peak pricing from 0:00-{win_start}:00 and "
                    f"{win_end}:00-24:00"
                )

        config["TOU_window_inputs"]["peak_wraps_midnight"] = peak_wraps_midnight
        config["TOU_window_inputs"]["win_start"] = win_start
        config["TOU_window_inputs"]["win_end"] = win_end
        st.session_state.pageICM_session_state["TOU_win_start"] = win_start
        st.session_state.pageICM_session_state["TOU_win_end"] = win_end

    if rand_start_str in scenarios or TOU_rand_str in scenarios:

        with st.expander("Provide random seed for stochastic strategies", expanded=True):
            random_seed = st.number_input("Random Seed", min_value=0, value=0, step=1)
        config["random_seed"] = random_seed

    if peak_shave_BES_str in scenarios:
        config["battery_inputs"] = {}
        with st.expander("Provide battery parameter", expanded=True):
            init_soc = st.number_input("Initial State of Battery (%)", min_value=10, max_value=90, value=50, step=5)
            station_limit_kW = st.number_input("Peak Shave Limit (kW)", min_value=0, max_value=2000, value=15, step=5)
            battery_kWh = st.number_input("Battery Size (kWh)", min_value=50, max_value=1000, value=150, step=50)

        config["battery_inputs"]["init_soc"] = init_soc
        config["battery_inputs"]["station_limit_kW"] = station_limit_kW
        config["battery_inputs"]["battery_kWh"] = battery_kWh

    st.divider()
    col_run, col_reset = st.columns(2)
    run_simulation_clicked = col_run.button(
        "Run Simulation",
        type="primary",
        width='stretch',
    )
    reset_inputs_clicked = col_reset.button(
        "Reset Inputs",
        width='stretch',
    )

if reset_inputs_clicked:
    start_over()
    st.rerun()


# Run Caldera Here

if "last_run_plot_df" not in st.session_state.pageICM_session_state:
    st.session_state.pageICM_session_state["last_run_plot_df"] = None
if "last_run_price_result" not in st.session_state.pageICM_session_state:
    st.session_state.pageICM_session_state["last_run_price_result"] = None
if "last_run_signature" not in st.session_state.pageICM_session_state:
    st.session_state.pageICM_session_state["last_run_signature"] = None

time_col = "sim_time_hours"
current_run_signature = repr(
    {
        "cost_structure": cost_structure,
        "scenarios": scenarios,
        "config": config,
    }
)

st.subheader("Current Configuration")
summary_lines = [
    f"Cost Structure: {cost_structure}",
    f"Charging Strategies: {', '.join(scenarios) if scenarios else 'None'}",
]

if flat_price_str in config:
    summary_lines.append(f"Electricity Price: \\${config[flat_price_str]['flat_price']:.2f}/kWh")
elif TOU_price_str in config:
    summary_lines.append(
        f"TOU Prices: Peak \\${config[TOU_price_str]['peak_price']:.2f}/kWh, "
        f"Off-peak \\${config[TOU_price_str]['offpeak_price']:.2f}/kWh"
    )
elif demand_charge_price_str in config:
    summary_lines.append(
        f"Demand Prices: Energy \\${config[demand_charge_price_str]['energy_price']:.2f}/kWh, "
        f"Capacity \\${config[demand_charge_price_str]['capacity_price']:.2f}/kW"
    )

if "TOU_window_inputs" in config:
    summary_lines.append(
        f"TOU Window: {config['TOU_window_inputs']['win_start']}:00 to {config['TOU_window_inputs']['win_end']}:00 "
        f"(crosses midnight: {config['TOU_window_inputs']['peak_wraps_midnight']})"
    )
if "random_seed" in config:
    summary_lines.append(f"Random Seed: {config['random_seed']}")
if "battery_inputs" in config:
    summary_lines.append(
        f"Battery: SoC {config['battery_inputs']['init_soc']}%, "
        f"Limit {config['battery_inputs']['station_limit_kW']} kW, "
        f"Size {config['battery_inputs']['battery_kWh']} kWh"
    )

for line in summary_lines:
    st.caption(line)
st.divider()

if run_simulation_clicked:
    with st.spinner("Refreshing results with new inputs..."):
        all_power_profile = {}

        for strategy in scenarios:

            if strategy != peak_shave_BES_str:
                df = run_icm_sim(
                    dwell_events_data,
                    station_configuration_data,
                    ev_types_data,
                    charger_types_data,
                    strategy,
                    config,
                    icm_inputs_dir,
                    simulation_length_days,
                )
            else:
                df = run_icm_sim(
                    dwell_events_data,
                    station_configuration_data,
                    ev_types_data,
                    charger_types_data,
                    uncontrolled_str,
                    config,
                    icm_inputs_dir,
                    simulation_length_days,
                )
                df[strategy] = run_bess_sim(df[uncontrolled_str], config)
                df = df.drop(uncontrolled_str, axis = 1)
                print(df)
            
            # identify the power column 
            power_cols = [c for c in df.columns if c != time_col]
            if len(power_cols) != 1:
                raise ValueError(f"{strategy}: expected 1 power column, got {power_cols}")

            power_col = power_cols[0]
            s = df.set_index(time_col)[power_col]
            s.name = str(strategy)
            all_power_profile[strategy] = s

        #
        # align on time index and make wide dataframe: index=time, columns=scenarios
        plot_df = pd.concat(all_power_profile.values(), axis=1).reset_index()

    with st.spinner("Calculating costs..."):
        price_result = calculate_electricity_price(plot_df, scenarios, config)

    st.session_state.pageICM_session_state["last_run_plot_df"] = plot_df
    st.session_state.pageICM_session_state["last_run_price_result"] = price_result
    st.session_state.pageICM_session_state["last_run_signature"] = current_run_signature

if st.session_state.pageICM_session_state["last_run_plot_df"] is None or st.session_state.pageICM_session_state["last_run_price_result"] is None:
    st.info("Set your inputs in the sidebar, then click Run Simulation.")
    st.stop()

if st.session_state.pageICM_session_state["last_run_signature"] != current_run_signature:
    st.info("Inputs changed. Click Run Simulation to refresh results.")

plot_df = st.session_state.pageICM_session_state["last_run_plot_df"]
price_result = st.session_state.pageICM_session_state["last_run_price_result"]

# Streamlit chart: multiple y columns on same plot
st.subheader("Power Profile")
time_cols_list = [c for c in plot_df.columns if c.startswith("sim_time_hours")]
y_cols = [c for c in plot_df.columns if (c not in time_cols_list) ]
if y_cols:
    fig = go.Figure()
    for line_name in y_cols:
        fig.add_trace(
            go.Scatter(
                x=plot_df[time_col],
                y=plot_df[line_name],
                mode="lines",
                name=line_name,
            )
        )

    fig.update_layout(
        xaxis_title="Simulation Time (hours)",
        yaxis_title="Power (kW)",
        legend_title="Strategy",
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No power profile lines available to plot.")

show_optional_dataframe(
    checkbox_label="Show Result Data",
    subheader="Power Profile Result Data",
    df=plot_df,
)


st.subheader("Total Electricity Cost by Control Strategy")

# Create 4 columns
cols = st.columns(4)

for i, (strategy, cost) in enumerate(price_result.items()):
    with cols[i % 4]:
        st.metric(
            label=strategy,
            value=f"${cost:,.2f}"
        )


cost_df = pd.DataFrame.from_dict(
    price_result,
    orient="index",
    columns=["Total Cost ($)"]
)

cost_chart_df = (
    cost_df.reset_index()
    .rename(columns={"index": "Control Strategy"})
    .sort_values("Total Cost ($)", ascending=True)
)

min_cost = cost_chart_df["Total Cost ($)"].min()
cost_chart_df["is_lowest_cost"] = cost_chart_df["Total Cost ($)"] == min_cost
strategy_order = cost_chart_df["Control Strategy"].tolist()

bars = alt.Chart(cost_chart_df).mark_bar(cornerRadiusEnd=6).encode(
    y=alt.Y(
        "Control Strategy:N",
        sort=strategy_order,
        title=None
    ),
    x=alt.X(
        "Total Cost ($):Q",
        title="Total Cost ($)",
        axis=alt.Axis(format="$,.2f")
    ),
    color=alt.condition(
        "datum.is_lowest_cost",
        alt.value("#2E8B57"),
        alt.value("#4C78A8")
    ),
    tooltip=[
        alt.Tooltip("Control Strategy:N", title="Control Strategy"),
        alt.Tooltip("Total Cost ($):Q", title="Total Cost", format="$,.2f"),
    ],
)

labels = alt.Chart(cost_chart_df).mark_text(
    align="left",
    baseline="middle",
    dx=6
).encode(
    y=alt.Y("Control Strategy:N", sort=strategy_order),
    x=alt.X("Total Cost ($):Q"),
    text=alt.Text("Total Cost ($):Q", format="$,.2f"),
)

chart_height = max(260, 44 * len(cost_chart_df))
st.altair_chart((bars + labels).properties(height=chart_height), width='stretch')
st.caption("Green bar indicates the lowest total cost.")
