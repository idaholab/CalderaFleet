# Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

import streamlit as st
from pathlib import Path
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import tempfile
from app.ui_helpers import (
    LOGO_PATH,
    render_logo,
    render_footer,
    set_initial_global_variables_in_session_state
)

st.set_page_config(
    page_title="CalderaFleet Workflows",
    page_icon=LOGO_PATH,
    layout="wide",
    initial_sidebar_state="collapsed",
)

set_initial_global_variables_in_session_state()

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
    
            
workflows_keys_list = [
    #"osrm_map_load",
    "cdm_analysis",
    "icm_analysis"
]                                                     
colunns_tuple = st.columns(len(workflows_keys_list), gap="large")
col_index = 0
for wf_key in workflows_keys_list:
    workflow = st.session_state.workflows_dict[wf_key]
    with colunns_tuple[col_index]:
        if st.button(
            workflow["title"],
            key=f"workflow_button_{workflow['key']}",
            width='stretch',
            disabled=not workflow["enabled"],
        ):
            st.session_state["selected_workflow"] = workflow["key"]
            st.switch_page(workflow["target_page"])
        st.text(workflow["description"])
    col_index += 1

render_footer()
