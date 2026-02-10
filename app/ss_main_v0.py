import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path    ###    Note:   to get string version do this: str( p.resolve() )
from PIL import Image
import uuid
import tempfile

LOGO_PATH = Path(__file__).resolve().parent.parent / "assets" / "CALDERACDM_Logo_Horz.jpg"

upload_base = Path(tempfile.gettempdir())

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

# 1) Initialize your "route" once
if "start_mode" not in st.session_state:
    st.session_state.start_mode = None   # or "a"/"b"
if "page" not in st.session_state:
    st.session_state.page = "start"      # "start" | "main"

def choose(mode: str):
    st.session_state.start_mode = mode
    st.session_state.page = "main"


path_A_title = "Start with Agent-Itineraries Simulation"
path_B_title = "Start with Power-Profile Simulation"

# 2) Start page buttons
start_page_disabled_buttons = (st.session_state.page != "start")
st.title("Choose Starting Point")
col1, col2 = st.columns(2)
with col1:
    st.button(path_A_title, use_container_width=True, on_click=choose, args=("A",), disabled=start_page_disabled_buttons)

with col2:
    st.button(path_B_title, use_container_width=True, on_click=choose, args=("B",), disabled=start_page_disabled_buttons)

if st.session_state.page == "start":
    st.stop()  # don't render the rest until they choose



#############################
##### HELPER FUNCTIONS ######
#############################


# --- helper function ---
def persist_upload(uploaded_file, base_dir: Path) -> Path:
    base_dir.mkdir(parents=True, exist_ok=True)
    run_dir = base_dir / str(uuid.uuid4())
    run_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(uploaded_file.name).name
    dest = run_dir / safe_name
    dest.write_bytes(uploaded_file.getbuffer())
    return dest



# --- helper function ---
def validate_move_events_csv_file(csv_path: Path):
    df = pd.read_csv(csv_path)
    return True, "loaded successfully", df



# --- helper function ---
def validate_dwell_events_csv_file(csv_path: Path):
    df = pd.read_csv(csv_path)
    return True, "loaded successfully", df



# --- helper function ---
def upload_csv_file_from_user( header_string, help_string ):
    st.header(header_string)
    uploaded = st.file_uploader(
        header_string,
        type="csv",
        accept_multiple_files=False,
        help=help_string,
        disabled=False,
        label_visibility="visible",
    )
    if uploaded is None:
        st.info("Upload a CSV to continue.")
        st.stop()
    
    uploaded_path = persist_upload(uploaded, upload_base)
    st.write("Data Uploaded to : {}".format(uploaded_path))
    
    data_load_state = st.text('Validating Data')
    ok, msg, data = validate_move_events_csv_file(uploaded_path)
    
    return data_load_state, ok, msg, data






# --- helper function ---
def pathway_A():

    #########################
    ####   Pathway A   ######
    #########################
    
    ## --------------
    ## Set the paths.
    ## --------------
    
    sim_dir = upload_base / "sim_dir"
    sim_dir.mkdir()

    #############################
    ## INPUTS DIR AND SUB DIRS ##
    #############################
    
    inputs_dir = sim_dir / "inputs"
    inputs_dir.mkdir()
    
    CE_class_dir = inputs_dir / "CE_class"
    CE_class_dir.mkdir()
    
    charging_models_dir = inputs_dir / "charging_models"
    charging_models_dir.mkdir()
    
    costs_dir = inputs_dir / "costs"
    costs_dir.mkdir()
    
    itin_caches_dir_BASE_NAME = "itin_caches"
    itin_caches_dir = inputs_dir / itin_caches_dir_BASE_NAME
    itin_caches_dir.mkdir()
    
    itineraries_dir_BASE_NAME = "itineraries"
    itineraries_dir = inputs_dir / itineraries_dir_BASE_NAME
    itineraries_dir.mkdir()
    
    station_usage_dir = inputs_dir / "station_usage"
    station_usage_dir.mkdir()
    station_usage_LD_HPC_dir = station_usage_dir / "LD_HPC"
    station_usage_LD_HPC_dir.mkdir()
    
    topology_dir_BASE_NAME = "topology"
    topology_dir = inputs_dir / topology_dir_BASE_NAME
    topology_dir.mkdir()
    
    ### TODO: After loading 'global.json', make a dir with each CE_class name in 'CE_class'.
    ### TODO: After loading 'global.json', make a dir with each CE_class name in 'itin_caches'.
    ### TODO: After loading 'global.json', make a dir with each CE_class name in 'itineraries'.
    
    ###################
    ##  OUTPUTS DIR  ##
    ###################
    
    outputs_dir = sim_dir / "outputs"
    outputs_dir.mkdir()
    
    ## Files to upload or generate:
    ##    global.json
    ##    itinerary_initial_socs_v2.csv        (for each CE_class)
    ##    itinerary_target_final_socs_v2.csv   (for each CE_class)
    ##    itinerary_move_events_v2.csv         (for each CE_class)
    ##    Files for inputs/costs
    ##    station_usage_base.csv               (Generate??)
    ##    station_usage_results.json           (Generate??)
    ##    SE.csv                               (topology)
    ##    station.csv                          (topology)
    
    
    




# --- helper function ---
def pathway_B():
    
    #########################
    ####   Pathway B   ######
    #########################
    
    
    upload_dwell_events_file_str = "Upload Dwell-Events File"
    upload_dwell_events_help_str = "Dwell Events are when the EV is parked next to a charger"
    data_load_state, ok, msg, data = upload_csv_file_from_user( upload_dwell_events_file_str, upload_dwell_events_help_str )

    if ok:
        data_load_state.write("Data Validation Successfull !!!")
    else:
        st.error(f"Validation failed: {msg}")
        st.stop()

    if st.checkbox('Show Dwell Data'):
        st.subheader('Raw data')
        st.write(data)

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

    DATE_COLUMN = 'date/time'
    DATA_URL = ('https://s3-us-west-2.amazonaws.com/'
             'streamlit-demo-data/uber-raw-data-sep14.csv.gz')

    @st.cache_data
    def load_data(nrows):
        data = pd.read_csv(DATA_URL, nrows=nrows)
        lowercase = lambda x: str(x).lower()
        data.rename(lowercase, axis='columns', inplace=True)
        data[DATE_COLUMN] = pd.to_datetime(data[DATE_COLUMN])
        return data

    # Create a text element and let the reader know the data is loading.
    data_load_state = st.text('Loading data...')
    # Load 10,000 rows of data into the dataframe.
    data = load_data(10000)
    # Notify the reader that the data was successfully loaded.
    data_load_state.text("Done! (using st.cache_data)")

    if st.checkbox('Show raw data'):
        st.subheader('Raw data')
        st.write(data)

    st.subheader('Number of pickups by hour')

    hist_values = np.histogram(
        data[DATE_COLUMN].dt.hour, bins=24, range=(0,24))[0]

    st.bar_chart(hist_values)


    hour_to_filter = st.slider('hour', 0, 23, 17)  # min: 0h, max: 23h, default: 17h
    filtered_data = data[data[DATE_COLUMN].dt.hour == hour_to_filter]
    st.subheader(f'Map of all pickups at {hour_to_filter}:00')
    st.map(filtered_data)








################################
####   Primary Run  ######
################################


if st.session_state.start_mode == "A":
    st.title(path_A_title)
    pathway_A()
    #pathway_B()

elif st.session_state.start_mode == "B":
    st.title(path_B_title)
    pathway_B()

else:
    st.warning("No start mode selected.")



















