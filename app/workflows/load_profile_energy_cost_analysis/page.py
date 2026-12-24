# Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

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

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
PATH_TO_DEFAULT_CHARGING_MODELS = PROJECT_ROOT / "default_charging_models"

CHARGING_STRATEGIES_DOCS_URL = "https://idaholab.github.io/CalderaFleet/workflows/power-demand-profile-energy-cost-analysis/#charging-strategies"

from app.workflows.load_profile_energy_cost_analysis.icm import (
    run_icm_sim,
    station_id_to_grid_node_id,
)
from app.validation import (
    validate_charger_types_dataframe,
    validate_dwell_events_dataframe,
    validate_electric_vehicle_types_dataframe,
    validate_icm_workbook_sheet_names,
    validate_station_configuration_dataframe,
    validate_locations_dataframe,
    validate_station_locations_dataframe
)
from app.ui_helpers import (
    LOGO_PATH,
    DEBUG_MODE,
    set_initial_global_variables_in_session_state,
    inject_button_styles,
    load_csv,
    render_logo,
    get_station_id_string_with_location_description,
    render_station_selector,
    show_optional_dataframe,
    upload_excel_workbook_section,
    file_copy_with_checks,
)
from app.user_friendly_files_process import (
    convert_electric_vehicle_types_to_ev_inputs_dataframe,
    convert_charger_types_to_EVSE_inputs_dataframe,
    convert_EVSE_inputs_to_charger_types_dataframe
)

from app.workflows.load_profile_energy_cost_analysis.bess import run_bess_sim
from app.workflows.load_profile_energy_cost_analysis.cost_functions import (
    calculate_electricity_price,
    demand_charge_proration_factor,
    simulated_days,
)
from app.validation import (
    ELECTRIC_VEHICLE_TYPES_BASE_NAME,
    CHARGER_TYPES_BASE_NAME,
    FLEET_VEHICLES_BASE_NAME,
    LOCATIONS_BASE_NAME,
    STATION_LOCATIONS_BASE_NAME,
    TRIPS_BASE_NAME,
    DWELL_CHARGING_BASE_NAME,
    MIDROUTE_CHARGING_BASE_NAME,
    STATION_CONFIGURATION_BASE_NAME,
    DWELL_EVENTS_BASE_NAME,
    REQUIRED_CHARGER_TYPES_COLUMNS,
    REQUIRED_MIDROUTE_CHARGING_COLUMNS,
    REQUIRED_DWELL_CHARGING_COLUMNS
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

if "ICM_input_files_source_mode" not in st.session_state.pageICM_session_state:
    st.session_state.pageICM_session_state["ICM_input_files_source_mode"] = "UPLOAD"
if "icm_input_files_source_mode_radio" not in st.session_state:
    st.session_state.icm_input_files_source_mode_radio = (
        st.session_state.pageICM_session_state["ICM_input_files_source_mode"]
    )

inject_button_styles()
render_logo(LOGO_PATH)

def start_over():
    keys_that_persist = set([])
    for key in list(st.session_state.pageICM_session_state.keys()):
        if( not (key in keys_that_persist) ):
            del st.session_state.pageICM_session_state[key]

home_col, startover_col, _ = st.columns((1, 1, 2))
with home_col:
    try:
        if st.button(
                "Back to Home",
                icon=":material/home:",
                key="back_to_home_02",
            ):
            st.switch_page("home.py")

    except Exception:
        st.caption("Home navigation is available when this workflow is opened from the main app.")
with startover_col:
    if( st.button("Start Over", icon=":material/restart_alt:", on_click=start_over, key="start_over_03") ):
        st.rerun()



if( "icm_inputs_dir" not in st.session_state.pageICM_session_state ):
    st.session_state.pageICM_session_state["icm_inputs_dir"] = ( st.session_state.icm_run_dir / "inputs" )
    st.session_state.pageICM_session_state["icm_inputs_dir"].mkdir(parents=True, exist_ok=True)
icm_inputs_dir = st.session_state.pageICM_session_state["icm_inputs_dir"]


st.title("Station Power Demand Profile and Energy Cost Analysis")

INTRO_PARAGRAPHS = [
    "This section of CalderaFleet is designed to allow users to view and analyze the power profiles associated with their selected station locations. Users upload an input file which defines the number and type of chargers located at each station, the location, and start and end time of each vehicle’s dwell events at each of the chargers, and the SOC level with which each vehicle starts and target end each dwell event. Users must also include the vehicle types, the vehicles’ battery sizes in kWh, and the vehicles’ efficiency in miles per kWh. Sample/template files are included here (LINK TO DOWNLOAD). After uploading this input file, users select a station on which to focus their initial analysis and provide an electricity tariff structure and rates being considered. Then the users define the charging strategies they’d like to assess. Based on the parameters that the users select for each of these charging strategies, the tool simulates the charging load profiles for the whole duration of the simulation that users specified in their input files. The tool also compares the effect of the various charging strategies selected by the user on electricity costs at the charging station.",
    "Use cases for this include fleet operators considering constructing and operating their own charging infrastructure. These developers may wish to analyze the likely load profiles of their charging stations, or to assess what kind of available charging strategy might best suit their needs and calculate their likely electricity costs. A utility or regulatory commission may also wish to use this section of the tool to assess the likely load/grid impacts of different fleet charging stations under various charging management strategies.",
]

## The "seen" flag lives directly in st.session_state (not pageICM_session_state) so that
## "Start Over" does not bring the introduction back.
def _mark_intro_acknowledged():
    st.session_state["icm_intro_acknowledged"] = True

@st.dialog("About this workflow", width="large", on_dismiss=_mark_intro_acknowledged)
def show_intro_dialog():
    for paragraph in INTRO_PARAGRAPHS:
        st.write(paragraph)
    if st.button("Continue", type="primary", key="icm_intro_continue"):
        _mark_intro_acknowledged()
        st.rerun()

if not st.session_state.get("icm_intro_acknowledged", False):
    show_intro_dialog()

st.divider()

with st.expander("About this workflow", expanded=False):
    for paragraph in INTRO_PARAGRAPHS:
        st.write(paragraph)

st.text("Follow instructions in the sidebar on the left to begin.")

st.divider()

main_status_placeholder = st.empty()
with st.sidebar:
    
    if DEBUG_MODE:
        st.divider()
        st.text("Temp dir:   "+str(st.session_state.workspace_temp_dir))
        st.divider()
    
    st.header("Input Source")
    st.caption("Upload required files and validate before configuring strategies.")
    
    source_options = {
        "UPLOAD": "Upload workbook",
        "USER_FILES": "Select existing",
    }

    selected_source_mode = st.radio(
        "Choose where to get the ICM input workbook from.",
        options=list(source_options.keys()),
        format_func=lambda option: source_options[option],
        horizontal=True,
        key="icm_input_files_source_mode_radio",
    )

    st.session_state.pageICM_session_state["ICM_input_files_source_mode"] = selected_source_mode
    
    if( st.session_state.pageICM_session_state["ICM_input_files_source_mode"] == "UPLOAD" ):

        workbook_filename, workbook_sheet_names, workbook_sheets = upload_excel_workbook_section(
            title="",
            label="Upload Excel workbook (.xlsx)",
            help_text=(
                "Workbook sheets include "+ELECTRIC_VEHICLE_TYPES_BASE_NAME+", "+\
                CHARGER_TYPES_BASE_NAME+", "+STATION_CONFIGURATION_BASE_NAME+", and "+DWELL_EVENTS_BASE_NAME+"."
            ),
            key="icm_input_workbook_upload",
            caption_text="Upload Excel workbook (.xlsx)",
            label_visibility="collapsed",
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
        
        ## The directories where the CDM outputs 
        cdm_foricm_outputs_dir = st.session_state.cdm_foricm_outputs_dir
        
        ## --- helper function ---
        def generate_XLSX_FILE_list():
            full_path_ce_icm_options_set = set()
            for check_in_dir in [icm_inputs_dir,cdm_foricm_outputs_dir]:
                if os.path.exists(check_in_dir):
                    for fnam in os.listdir(check_in_dir):
                        full_path = os.path.join(check_in_dir, fnam)
                        if os.path.isfile(full_path):
                            if( fnam[-5:] == ".xlsx" ):
                                full_path_ce_icm_options_set.add( ( full_path, full_path.removeprefix(str(st.session_state.workspace_temp_dir)) ) )
            full_path_ce_icm_options_list = list(full_path_ce_icm_options_set)
            full_path_ce_icm_options_list.sort()
            return full_path_ce_icm_options_list
        
        # We initially get a list of pairs of [(full_path,short_name),..,..]
        XLSX_options_PAIRS_list = generate_XLSX_FILE_list()
        
        # unpack the full path lists
        XLSX_options_FULLPATH_list = [ x[0] for x in XLSX_options_PAIRS_list ]
        
        # unpack the short name lists
        XLSX_options_SHORTNAME_list = [ x[1] for x in XLSX_options_PAIRS_list ]
        
        ## Making a selection box for the user to select the .xlsx file.
        st.caption("Select a .xlsx file containing the inputs.")
        src_XLSX_SHORT_file_path = st.selectbox(
            "Select a .xlsx file containing the inputs.",
            XLSX_options_SHORTNAME_list,
            index=0,  # default index
            label_visibility="collapsed",
        )
        
        ## Get the full path from the short name.
        if( len(XLSX_options_FULLPATH_list) > 0 ):
            src_XLSX_file_path = XLSX_options_FULLPATH_list[ XLSX_options_SHORTNAME_list.index(src_XLSX_SHORT_file_path) ]
        else:
            src_XLSX_file_path = None
            
        
        if( src_XLSX_file_path == None ):
            st.caption("No .xlsx files are available to select. Switch to Upload workbook to continue.")
            st.stop()
        
        dst_XLSX_SHORT_file_path = os.path.join( icm_inputs_dir, Path(src_XLSX_file_path).name )
        file_copy_with_checks(src_XLSX_file_path, dst_XLSX_SHORT_file_path)
        workbook_filename = Path(dst_XLSX_SHORT_file_path)
        st.session_state.pageICM_session_state["icm_input_XLSX_file_path"] = workbook_filename
        workbook = pd.ExcelFile(workbook_filename)
        sheets = {sheet_name: workbook.parse(sheet_name) for sheet_name in workbook.sheet_names}
        workbook_sheet_names = workbook.sheet_names
        workbook_sheets = sheets
        workbook_data = dict({
            "filename": workbook_filename,
            "sheet_names": workbook_sheet_names,
            "sheets": workbook_sheets
        })
        st.session_state.pageICM_session_state["icm_input_workbook"] = workbook_data
        

    main_status_placeholder.info("Validating data...")
    try:
        workbook_data = st.session_state.pageICM_session_state["icm_input_workbook"]
        workbook_sheet_names = workbook_data["sheet_names"]
        workbook_sheets = workbook_data["sheets"]
        validate_icm_workbook_sheet_names(workbook_sheet_names)

        electric_vehicle_types_data = workbook_sheets[ELECTRIC_VEHICLE_TYPES_BASE_NAME]
        
        if( CHARGER_TYPES_BASE_NAME in workbook_sheets and workbook_sheets[CHARGER_TYPES_BASE_NAME] is not None ):
            charger_types_data = workbook_sheets[CHARGER_TYPES_BASE_NAME]
        else:
            evse_inputs_df = pd.read_csv( os.path.join( PATH_TO_DEFAULT_CHARGING_MODELS, "EVSE_inputs.csv" ), keep_default_na = False, index_col = False )
            charger_types_data = convert_EVSE_inputs_to_charger_types_dataframe( evse_inputs_df )
        
        station_configuration_data = workbook_sheets[STATION_CONFIGURATION_BASE_NAME]
        dwell_events_data = workbook_sheets[DWELL_EVENTS_BASE_NAME]
        
        # -- helper to ensure expected dictionary format --
        def convert_dict_string_keys_to_int_keys(old_dict):
            new_dict = dict()
            for key in old_dict:
                new_dict[int(key)] = old_dict[key]
            return new_dict
        
        if( LOCATIONS_BASE_NAME in workbook_sheets and workbook_sheets[LOCATIONS_BASE_NAME] is not None ):
            locations_data = workbook_sheets[LOCATIONS_BASE_NAME]
            locations_data = validate_locations_dataframe( locations_data, LOCATIONS_BASE_NAME+".csv" )
            locationid_to_shortdesc_map = convert_dict_string_keys_to_int_keys( locations_data.set_index("location_id")["short_description"].to_dict() )
            locationid_to_longdesc_map = convert_dict_string_keys_to_int_keys( locations_data.set_index("location_id")["long_description"].to_dict() )
        else:
            locations_data = None
            locationid_to_shortdesc_map = None
            locationid_to_longdesc_map = None
        
        if( STATION_LOCATIONS_BASE_NAME in workbook_sheets and workbook_sheets[STATION_LOCATIONS_BASE_NAME] is not None ):
            station_locs_data = workbook_sheets[STATION_LOCATIONS_BASE_NAME]
            station_locs_data = validate_station_locations_dataframe( station_locs_data, STATION_LOCATIONS_BASE_NAME+".csv" )
            stationid_to_locationid_map = convert_dict_string_keys_to_int_keys( station_locs_data.set_index("station_id")["location_id"].to_dict() )
            stationid_to_stationtype_map = convert_dict_string_keys_to_int_keys( station_locs_data.set_index("station_id")["station_type"].to_dict() )
        else:
            station_locs_data = None
            stationid_to_locationid_map = None
            stationid_to_stationtype_map = None

        electric_vehicle_types_uploaded_path = Path(ELECTRIC_VEHICLE_TYPES_BASE_NAME+".csv")
        charger_types_uploaded_path = Path(CHARGER_TYPES_BASE_NAME+".csv")
        station_configuration_uploaded_path = Path(STATION_CONFIGURATION_BASE_NAME+".csv")
        dwell_events_uploaded_path = Path(DWELL_EVENTS_BASE_NAME+".csv")
        
        electric_vehicle_types_data = validate_electric_vehicle_types_dataframe(
            electric_vehicle_types_data,
            csv_path=electric_vehicle_types_uploaded_path,
        )
        icm_ev_inputs_data = convert_electric_vehicle_types_to_ev_inputs_dataframe( electric_vehicle_types_data )
        charger_types_data = validate_charger_types_dataframe(
            charger_types_data,
            csv_path=charger_types_uploaded_path,
        )
        allowed_charger_types = charger_types_data["charger_type"]
        evse_inputs_data = convert_charger_types_to_EVSE_inputs_dataframe( charger_types_data )
        station_configuration_data = validate_station_configuration_dataframe(
            station_configuration_data,
            csv_path=station_configuration_uploaded_path,
            allowed_charger_types=allowed_charger_types,
        )
        dwell_events_data = validate_dwell_events_dataframe(
            dwell_events_data,
            csv_path=dwell_events_uploaded_path,
            allowed_charger_ids=station_configuration_data["charger_id"],
            allowed_ev_types=electric_vehicle_types_data["vehicle_type"],
        )

    except Exception as exc:
        main_status_placeholder.error(f"Validation failed: {exc}")
        st.stop()

unique_station_ids = sorted(station_configuration_data["station_id"].unique().tolist())
with main_status_placeholder.container():
    st.success("Selected input loaded and validated.")
    st.caption(
        f"Stations: {len(unique_station_ids):,} | "
        f"Station Configurations: {len(station_configuration_data):,} rows | "
        f"Dwell Events: {len(dwell_events_data):,} rows"
    )

with st.expander("Uploaded Input Data", expanded=False):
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

st.write("Follow instructions in the sidebar on the left to continue.") 

with st.sidebar:
    if st.button("Verify Input Source Selection",key="cost_profile_page_verify_input_source_selection_button_key"):
        st.session_state.pageICM_session_state["cost_profile_page_input_source_selection_button_was_pushed"] = True
        st.rerun()
    if( "cost_profile_page_input_source_selection_button_was_pushed" not in st.session_state.pageICM_session_state ):
        st.stop()

st.write("Select a station in the sidebar on the left to continue.")

with st.sidebar:
    st.divider()
    unique_station_ids, selected_station_id = render_station_selector(
        station_configuration_data=station_configuration_data,
        page_session_state=st.session_state.pageICM_session_state,
        session_key="selected_station_id",
        stationid_to_locationid_map = stationid_to_locationid_map,
        stationid_to_stationtype_map = stationid_to_stationtype_map,
        locationid_to_shortdesc_map = locationid_to_shortdesc_map,
        locationid_to_longdesc_map = locationid_to_longdesc_map,
    )

    if selected_station_id is None:
        st.stop()

    st.divider()


#############################################
### Determine the number of days of the   ###
### simulation based on dwell_events_data ###
#############################################

min_start_time = min( dwell_events_data["dwell_start_time"].to_list() )
max_end_time = max( dwell_events_data["dwell_end_time"].to_list() )
simulation_length_days = int( numpy.ceil( (max_end_time - min_start_time).total_seconds() / 86400.0 ) )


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
                "Capacity price ($/kW per billing period)",
                min_value=0.0,
                value=10.0,
                step=0.5
            )
            billing_period_days = st.number_input(
                "Billing period (days)",
                min_value=1,
                value=30,
                step=1,
            )
            st.caption(
                "The capacity price is charged once per billing period on the peak demand. "
                f"The simulation covers about {simulation_length_days} day(s), so the demand charge is "
                f"prorated to {simulation_length_days}/{billing_period_days} of the billing period."
            )
        config[demand_charge_price_str]["energy_price"] = energy_price
        config[demand_charge_price_str]["capacity_price"] = capacity_price
        config[demand_charge_price_str]["billing_period_days"] = billing_period_days

    st.divider()
    st.subheader("Select Charging Strategy")
    st.caption(
        "Pick one or more strategies to compare under the selected cost structure. "
        f"[What do these strategies do?]({CHARGING_STRATEGIES_DOCS_URL})"
    )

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

    ## For each cost structure: what lowers cost, and the strategies that are not designed to
    ## do that, with what they do instead. Shown as a note when such a strategy is selected.
    uncontrolled_note = "the baseline for comparison. Each vehicle charges as soon as it plugs in."
    strategy_fit_by_cost_structure = {
        flat_price_str: {
            "goal": "Under a flat price, cost depends only on how much energy is used, not when it is used.",
            "lead_in": "These selected strategies are not designed to reduce energy use:",
            "not_designed_for": {
                TOU_imm_str: "only changes when charging happens.",
                TOU_rand_str: "only changes when charging happens.",
                rand_start_str: "only changes when charging happens.",
                peak_shave_BES_str: "caps the station's peak power with a battery. Charging the battery adds energy use, including battery losses.",
            },
        },
        TOU_price_str: {
            "goal": "Under time-of-use pricing, cost is lowest when charging happens in off-peak hours.",
            "lead_in": "These selected strategies are not designed to move charging into off-peak hours:",
            "not_designed_for": {
                uncontrolled_str: uncontrolled_note + " It does not prioritize off-peak hours.",
                rand_start_str: "starts each charging session at a random time during the dwell, regardless of peak or off-peak hours.",
                peak_shave_BES_str: "caps the station's peak power with a battery, regardless of peak or off-peak hours.",
            },
        },
        demand_charge_price_str: {
            "goal": "Under demand charge pricing, cost is lowest when the station's peak power is kept low.",
            "lead_in": "These selected strategies are not designed to lower the station's peak power:",
            "not_designed_for": {
                uncontrolled_str: uncontrolled_note + " Sessions that overlap add up to the station's peak.",
                TOU_imm_str: "moves charging to the start of the off-peak period, so many vehicles can start charging at once.",
                TOU_rand_str: "moves charging into the off-peak period. It targets off-peak hours, not the station's peak power.",
            },
        },
    }

    st.caption(
        f"Recommended strategies for {cost_structure.lower()} are preselected: "
        f"{', '.join(recommended_scenarios_by_cost_structure[cost_structure])}. "
        "Uncontrolled is included as the baseline for comparison. You can add or remove strategies."
    )

    scenarios = st.multiselect(
        "What charging strategies do you want to include?",
        [uncontrolled_str, TOU_imm_str, TOU_rand_str, rand_start_str, peak_shave_BES_str],
        default=recommended_scenarios_by_cost_structure[cost_structure],
    )

    strategy_fit = strategy_fit_by_cost_structure[cost_structure]
    not_designed_for_notes = [
        f"- **{strategy}**: {note}"
        for strategy, note in strategy_fit["not_designed_for"].items()
        if strategy in scenarios
    ]
    if not_designed_for_notes:
        st.info(
            strategy_fit["goal"] + " " + strategy_fit["lead_in"] + "\n\n"
            + "\n".join(not_designed_for_notes)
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
            st.caption("The random seed ensures the simulation is repeatable across runs.")
        config["random_seed"] = random_seed

    if peak_shave_BES_str in scenarios:
        config["battery_inputs"] = {}
        with st.expander("Provide battery parameter", expanded=True):
            init_soc = st.slider("Initial State of Battery (%)",min_value=10,max_value=90,value=50,step=1)
            #init_soc = st.number_input("Initial State of Battery (%)", min_value=10, max_value=90, value=50, step=5)
            station_limit_kW = st.number_input("Peak Shave Limit (kW)", min_value=0, max_value=2000, value=15, step=5)
            battery_kWh = st.number_input("Battery Size (kWh)", min_value=50, max_value=1000, value=150, step=50)

        if init_soc <= 10:
            init_soc = 10.01
        if init_soc >= 90:
            init_soc = 89.99
        config["battery_inputs"]["init_soc"] = init_soc/100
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
if "last_run_selected_station_id" not in st.session_state.pageICM_session_state:
    st.session_state.pageICM_session_state["last_run_selected_station_id"] = None

time_col = "sim_time_hours"
selected_station_grid_node_id = station_id_to_grid_node_id(selected_station_id)
current_run_signature = repr(
    {
        "selected_station_id": selected_station_id,
        "cost_structure": cost_structure,
        "scenarios": scenarios,
        "config": config,
    }
)

with st.expander("Current Configuration", expanded=False):
    summary_lines = [
        f"Selected Station ID: {selected_station_id}",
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
            f"Capacity \\${config[demand_charge_price_str]['capacity_price']:.2f}/kW per "
            f"{config[demand_charge_price_str]['billing_period_days']}-day billing period"
        )

    if "TOU_window_inputs" in config:
        tou = config["TOU_window_inputs"]
        tou_start, tou_end = tou["win_start"], tou["win_end"]
        if not tou["peak_wraps_midnight"]:
            # Slider defines the peak period; off-peak is the remainder (wraps midnight).
            tou_peak = f"{tou_start}:00 to {tou_end}:00"
            tou_offpeak = f"{tou_end}:00 to {tou_start}:00 (next day)"
        else:
            # Slider defines the off-peak period; peak is the remainder (wraps midnight).
            tou_peak = f"{tou_end}:00 to {tou_start}:00 (next day)"
            tou_offpeak = f"{tou_start}:00 to {tou_end}:00"
        summary_lines.append(f"TOU peak period: {tou_peak}")
        summary_lines.append(f"TOU off-peak period: {tou_offpeak}")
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
                    icm_ev_inputs_data,
                    evse_inputs_data,
                    strategy,
                    config,
                    icm_inputs_dir,
                    simulation_length_days,
                )
                if selected_station_grid_node_id not in df.columns:
                    raise ValueError(
                        f"Selected station {selected_station_id} "
                        f"({selected_station_grid_node_id}) not found in ICM output."
                    )
                s = df.set_index(time_col)[selected_station_grid_node_id]
            else:
                df = run_icm_sim(
                    dwell_events_data,
                    station_configuration_data,
                    icm_ev_inputs_data,
                    evse_inputs_data,
                    uncontrolled_str,
                    config,
                    icm_inputs_dir,
                    simulation_length_days,
                )
                if selected_station_grid_node_id not in df.columns:
                    raise ValueError(
                        f"Selected station {selected_station_id} "
                        f"({selected_station_grid_node_id}) not found in ICM output."
                    )
                bess_power_profile = run_bess_sim(df[selected_station_grid_node_id], config)
                s = pd.Series(
                    bess_power_profile,
                    index=df[time_col],
                )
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
    st.session_state.pageICM_session_state["last_run_selected_station_id"] = selected_station_id

if st.session_state.pageICM_session_state["last_run_plot_df"] is None or st.session_state.pageICM_session_state["last_run_price_result"] is None:
    st.info("Set your inputs in the sidebar, then click Run Simulation.")
    st.stop()

if st.session_state.pageICM_session_state["last_run_signature"] != current_run_signature:
    st.info("Inputs changed. Click Run Simulation to refresh results.")
    st.stop()

plot_df = st.session_state.pageICM_session_state["last_run_plot_df"]
price_result = st.session_state.pageICM_session_state["last_run_price_result"]

# Streamlit chart: multiple y columns on same plot
station_description_str = get_station_id_string_with_location_description(
    int(st.session_state.pageICM_session_state["last_run_selected_station_id"]),
    stationid_to_locationid_map,
    stationid_to_stationtype_map,
    locationid_to_shortdesc_map,
    locationid_to_longdesc_map
)
st.subheader("Power Profile -- "+station_description_str)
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
        showlegend=True,
    )
    st.plotly_chart(fig, width="stretch")
else:
    st.info("No power profile lines available to plot.")

## Display-only headers. The underlying columns keep the raw strategy names because the
## cost functions and chart legend look them up by that name.
result_data_display_df = plot_df.rename(
    columns={
        c: c.strip().lower().replace(" ", "_") + "_power_profile_kW"
        for c in y_cols
    }
)

show_optional_dataframe(
    checkbox_label="Show Result Data",
    subheader="Power Profile Result Data",
    df=result_data_display_df,
)


st.subheader("Total Electricity Cost by Control Strategy -- "+station_description_str)

# Create 4 columns
cols = st.columns(4)

for i, (strategy, cost) in enumerate(price_result.items()):
    with cols[i % 4]:
        st.metric(
            label=strategy,
            value=f"${cost:,.2f}"
        )

if demand_charge_price_str in config:
    proration_factor = demand_charge_proration_factor(plot_df, config)
    st.caption(
        f"Demand charge prorated to {simulated_days(plot_df):.2f} simulated day(s) of a "
        f"{config[demand_charge_price_str]['billing_period_days']}-day billing period "
        f"(factor {proration_factor:.3f})."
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
