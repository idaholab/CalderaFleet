import streamlit as st
from pathlib import Path
import uuid

from icm import run_icm_sim
from ui_helpers import (
    ensure_run_dir,
    inject_button_styles,
    load_csv,
    render_logo,
    show_optional_dataframe,
    upload_csv_section,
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


BASE_DIR = SCRIPT_DIR.parent / "tmp"
run_dir = ensure_run_dir(BASE_DIR, str(uuid.uuid4()))

SE_uploaded_path = upload_csv_section(
    title="Supply Equipments",
    label="Upload Supply Equipments Data",
    help_text="Supply Equipments are chargers to which electric vehicles connect to charge.",
    run_dir=run_dir,
    uploaded_label_prefix="SE",
)


CE_uploaded_path = upload_csv_section(
    title="Dwell Events",
    label="Upload Dwell Events",
    help_text="Dwell Events are when the EV is parked next to a charger",
    run_dir=run_dir,
    uploaded_label_prefix="CE",
)


data_load_state = st.text("Validating Data")
try:
    CE_data = load_csv(CE_uploaded_path)
    SE_data = load_csv(SE_uploaded_path)
except Exception as exc:
    st.error(f"Validation failed: {exc}")
    st.stop()

data_load_state.write("Data Validation Successful !!!")

show_optional_dataframe(
    checkbox_label="Show Supply Equipment Data",
    subheader="Raw Supply Equipment data",
    df=SE_data,
)
show_optional_dataframe(
    checkbox_label="Show Dwell Data",
    subheader="Raw Dwell data",
    df=CE_data,
)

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
