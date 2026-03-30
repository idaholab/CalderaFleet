import streamlit as st
from pathlib import Path
import tempfile

from ui_helpers import render_logo

SCRIPT_DIR = Path(__file__).resolve().parent
LOGO_PATH = SCRIPT_DIR.parent / "assets" / "CALDERACDM_Logo_Horz.jpg"

#######################################
# Create the workspace work directories
#######################################
if "workspace_temp_dir" not in st.session_state:
    st.session_state.workspace_temp_dir_obj = tempfile.TemporaryDirectory()
    st.session_state.workspace_temp_dir = Path(st.session_state.workspace_temp_dir_obj.name)
    st.session_state.icm_run_dir = st.session_state.workspace_temp_dir / "icm"
    st.session_state.cdm_run_dir = st.session_state.workspace_temp_dir / "cdm"
    st.session_state.icm_run_dir.mkdir(parents=True, exist_ok=True)
    st.session_state.cdm_run_dir.mkdir(parents=True, exist_ok=True)

st.set_page_config(
    page_title="CalderaFleet Workflows",
    page_icon=LOGO_PATH,
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    div.stButton > button {
        width: 100%;
        min-height: 140px;
        font-size: 24px;
        font-weight: 700;
        border-radius: 12px;
        border: 2px solid #00AEEF;
        background-color: #F8FBFF;
        color: #0F172A;
        white-space: normal;
    }
    div.stButton > button:hover {
        border-color: #0284C7;
        box-shadow: 0 10px 20px rgba(2, 132, 199, 0.18);
        background-color: #EAF6FF;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

render_logo(LOGO_PATH)

st.title("Choose a Workflow")
st.text("Click a workflow button to launch it.")

workflows = [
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
                                                                                        
col1, col2 = st.columns(2, gap="large")
columns = [col1, col2]

for index, workflow in enumerate(workflows):
    with columns[index % 3]:
        if st.button(
            workflow["title"],
            key=f"workflow_button_{workflow['key']}",
            width='stretch',
            disabled=not workflow["enabled"],
        ):
            st.session_state["selected_workflow"] = workflow["key"]
            st.switch_page(workflow["target_page"])
        st.text(workflow["description"])
