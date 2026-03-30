from pathlib import Path

import streamlit as st

from ui_helpers import render_logo


SCRIPT_DIR = Path(__file__).resolve().parent
LOGO_PATH = SCRIPT_DIR.parent / "assets" / "CALDERACDM_Logo_Horz.jpg"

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
st.caption("Click a workflow card to launch it.")

workflows = [
    {
        "key": "agent_itineraries_1",
        "title": "Itinerary Electrification Validator",
        "description": "Evaluate fleet itineraries to confirm which can operate successfully as EVs and identify those that need changes to charging or vehicle assumptions.",
        "target_page": "pages/ss_main_v3.py",
        "enabled": True,
    },
    {
        "key": "icm_analysis",
        "title": "Station Demand and Energy Cost Analysis",
        "description": "Launches app/main.py and runs the existing ICM simulation page.",
        "target_page": "pages/1_load_profile_energy_cost_workflow.py",
        "enabled": True,
    },
    {
        "key": "map_extraction",
        "title": "Map Extraction for Itinerary Analysis",
        "description": ".",
        "target_page": "",
        "enabled": False,
    },
]

col1, col2, col3 = st.columns(3, gap="large")
columns = [col1, col2, col3]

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
        st.caption(workflow["description"])
