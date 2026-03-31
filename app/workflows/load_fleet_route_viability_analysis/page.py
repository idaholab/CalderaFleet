import streamlit as st
from pathlib import Path
import sys
import tempfile
import uuid
import pandas as pd
import altair as alt
import plotly.graph_objects as go
#import matplotlib.pyplot as plt

SCRIPT_DIR = Path(__file__).resolve().parent
PARENT_OF_APP = SCRIPT_DIR.parents[1]
PROJECT_ROOT = SCRIPT_DIR.parents[2]
if str(PARENT_OF_APP) not in sys.path:
    sys.path.insert(0, str(PARENT_OF_APP))

from app.ui_helpers import (
    set_initial_global_variables_in_session_state,
    inject_button_styles,
    load_csv,
    render_logo,
    show_optional_dataframe,
    upload_csv_section,
)

set_initial_global_variables_in_session_state()

LOGO_PATH = PROJECT_ROOT / "assets" / "CALDERACDM_Logo_Horz.jpg"

st.set_page_config(
    page_title="CalderaFleet",
    page_icon=LOGO_PATH,
    layout="wide",
)

inject_button_styles()
render_logo(LOGO_PATH)

home_col, _ = st.columns((1, 5))
with home_col:
    try:
        st.page_link(
            "home.py",
            label="Home",
            icon=":material/home:",
        )
    except Exception:
        st.caption("Home navigation is available when this workflow is opened from the main app.")

st.title("Fleet Route Viability Analysis")

# workflow = st.session_state.workflows_dict["osrm_map_load"]
# if st.button(
#     "Generate Map",
#     key=f"workflow_button_{workflow['key']}"+"_on_cdm_page"
# ):
#     st.session_state["selected_workflow"] = workflow["key"]
#     st.switch_page(workflow["target_page"])

# if st.button("Generate Map"):
#     st.switch_page("pages/0_load_OSRM_maps_workflow.py")


