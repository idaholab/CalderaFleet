import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
from PIL import Image
import uuid
import os

from icm import run_icm_sim


SCRIPT_DIR = Path(__file__).resolve().parent

LOGO_PATH = Path(__file__).resolve().parent.parent / "assets" / "CALDERACDM_Logo_Horz.jpg"

st.set_page_config(
    page_title="CalderaFleet",
    page_icon=LOGO_PATH,
    layout="wide",
)

st.markdown(
    """
    <style>

    div.stButton > button {
        width: 100%;
        height: 80px;
        font-size: 18px;
        font-weight: 600;
        border-radius: 12px;
        border: 2px solid #00AEEF;
        background-color: white;
        color: #111827;
        transition: all 0.2s ease-in-out;
    }

    div.stButton > button:hover {
        background-color: #00AEEF;
        color: white;
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(0, 174, 239, 0.35);
    }
    
    div.stButton > button:focus {
        outline: none;
        box-shadow: 0 0 0 3px rgba(0, 174, 239, 0.35);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

col1, col2, col3 = st.columns((1, 4, 1))
with col2:
    st.image(Image.open(LOGO_PATH))


BASE_DIR = os.path.join(SCRIPT_DIR, "..", "tmp")

if "run_dir" not in st.session_state:
    st.session_state.run_dir = os.path.join(BASE_DIR, str(uuid.uuid4()))

if not isinstance(st.session_state.run_dir, Path):
    st.session_state.run_dir = Path(st.session_state.run_dir)

st.session_state.run_dir.mkdir(parents=True, exist_ok=True)

def persist_upload(uploaded_file, run_dir: Path) -> Path:
    run_dir = Path(run_dir)
    safe_name = Path(uploaded_file.name).name
    dest = run_dir / safe_name
    dest.write_bytes(uploaded_file.getbuffer())
    return dest

st.title('Supply Equipments')

SE_uploaded = st.file_uploader(
    "Upload Supply Equipments Data",
    type="csv",
    accept_multiple_files=False,
    help="Supply Equipments are chargers to which electric vehicles connect to charge.",
    disabled=False,
    label_visibility="visible",
)

if SE_uploaded is None:
    st.info("Upload a CSV to continue.")
    st.stop()

def validate_supply_equipments(csv_path: Path):
    df = pd.read_csv(csv_path)
    return True, "loaded successfully", df

SE_uploaded_path = persist_upload(SE_uploaded, st.session_state.run_dir)
st.write("SE Data Uploaded to : {}".format(SE_uploaded_path))

#====================

st.title('Dwell Events')

CE_uploaded = st.file_uploader(
    "Upload Dwell Events",
    type="csv",
    accept_multiple_files=False,
    help="Dwell Events are when the EV is parked next to a charger",
    disabled=False,
    label_visibility="visible",
)

if CE_uploaded is None:
    st.info("Upload a CSV to continue.")
    st.stop()

def validate_dwell_events(csv_path):
    df = pd.read_csv(csv_path)
    return True, "loaded successfully", df

CE_uploaded_path = persist_upload(CE_uploaded, st.session_state.run_dir)

st.write("CE Data Uploaded to : {}".format(CE_uploaded_path))

#========================

data_load_state = st.text('Validating Data')
CE_ok, msg, CE_data = validate_dwell_events(CE_uploaded)
SE_ok, msg, SE_data = validate_dwell_events(SE_uploaded)


if CE_ok and SE_ok:
    data_load_state.write("Data Validation Successfull !!!")
else:
    st.error(f"Validation failed: {msg}")
    st.stop()

if st.checkbox('Show Supply Equipment Data'):
    st.subheader('Raw Supply Equipment data')
    st.write(SE_data)

if st.checkbox('Show Dwell Data'):
    st.subheader('Raw Dwell data')
    st.write(CE_data)

st.title("Choose an analysis")
c1, c2, c3 = st.columns(3)

if "analysis_mode" not in st.session_state:
    st.session_state["analysis_mode"] = None

with c1:
    if st.button("Power Profile Generation", 
    type="primary" if st.session_state["analysis_mode"] == "Caldera_ICM" else "secondary",
    use_container_width=True
    ):
        st.session_state["analysis_mode"] = "Caldera_ICM"

with c2:
    if st.button("Run Analysis 2",
    type="primary" if st.session_state["analysis_mode"] == "analysis2" else "secondary", 
    use_container_width=True
    ):
        st.session_state["analysis_mode"] = "analysis2"

with c3:
    if st.button("Run Analysis 3", 
    type="primary" if st.session_state["analysis_mode"] == "analysis3" else "secondary", 
    use_container_width=True
    ):
        st.session_state["analysis_mode"] = "analysis3"

mode = st.session_state["analysis_mode"]

if mode is None:
    st.info("Pick an analysis above.")
    st.stop()

mode = st.session_state.get("analysis_mode")

st.write(f"selected {mode}")
# Run Caldera Here

power_profile_df = run_icm_sim(CE_data, SE_data)

time_col = "sim_time_hours"
y_cols = [c for c in power_profile_df.columns if c != time_col]

# Streamlit native chart
st.line_chart(power_profile_df, x=time_col, y=y_cols)

if st.checkbox('Show Result'):
    st.subheader('Power Profile Result')
    st.write(power_profile_df)

tab1, tab2 = st.tabs(["Tab 1", "Tab2"])
tab1.write("this is tab 1")
tab2.write("this is tab 2")

# You can also use "with" notation:
with tab1:
    st.radio("Select one:", [1, 2])