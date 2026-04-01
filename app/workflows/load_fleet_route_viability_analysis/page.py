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
PROJECT_ROOT = SCRIPT_DIR.parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.ui_helpers import (
    set_initial_global_variables_in_session_state,
    inject_button_styles,
    load_csv,
    render_logo,
    show_optional_dataframe,
    upload_csv_section,
)

LOGO_PATH = PROJECT_ROOT / "assets" / "CALDERACDM_Logo_Horz.jpg"

st.set_page_config(
    page_title="CalderaFleet",
    page_icon=LOGO_PATH,
    layout="wide",
)

set_initial_global_variables_in_session_state()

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
 


 
workflow = st.session_state.workflows_dict["osrm_map_load"]
st.write("[0] Switching to page: " + workflow["target_page"] )
if st.button(
    "Generate Map",
    key=f"workflow_button_{workflow['key']}" #+"_on_cdm_page"
):
    st.session_state["selected_workflow"] = workflow["key"]
    st.switch_page(workflow["target_page"])





# if( st.button("TestButton Click For Fun") ):
#     st.session_state["test_button_was_clicked_13432348"] = True

# if( "test_button_was_clicked_13432348" in st.session_state ):
#     st.write("Test button was clicked!")
#     if( st.button("undo the click") ):
#         del st.session_state["test_button_was_clicked_13432348"]
#         st.rerun()
# else:
#     st.write("Else block.")
