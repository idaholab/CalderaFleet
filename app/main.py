import streamlit as st
from pathlib import Path
import uuid
import pandas as pd
#import matplotlib.pyplot as plt

from icm import run_icm_sim
from ui_helpers import (
    ensure_run_dir,
    inject_button_styles,
    load_csv,
    render_logo,
    show_optional_dataframe,
    upload_csv_section,
)

from bess import run_bess_sim

def flat_price_fun(strategy, df, strategy_config):
    price = strategy_config[strategy]["flat_price"]
    total_cost = (df[strategy].sum() / 60) * price
    return total_cost

def TOU_price_fun(strategy, df, strategy_config):     
    peak_wraps_midnight = strategy_config[strategy]["wraps_midnight"]
    win_start = strategy_config[strategy]["win_start"]
    win_end   = strategy_config[strategy]["win_end"]

    if not peak_wraps_midnight:
        off_peak_start = win_end - 24
        off_peak_end = win_start
    else:
        off_peak_start = win_end
        off_peak_end   = win_start

    if not peak_wraps_midnight:
        p_start = off_peak_end
        p_end = off_peak_start
        mask1 = df["sim_time_hours"] >= p_start
        mask2 =  df["sim_time_hours"] < p_end
        peak_df = df[mask1 & mask2]
        off_peak_df = df[~(mask1 & mask2)]
    else:
        op_start = off_peak_start
        op_end = off_peak_end
        mask1 = df["sim_time_hours"] >= op_start
        mask2 =  df["sim_time_hours"] < op_end
        off_peak_df = df[ mask1 & mask2]
        peak_df = df[~(mask1 & mask2)]

    peak_cost = (peak_df[strategy].sum() / 60) * strategy_config[strategy]["peak_price"]
    off_peak_cost = (off_peak_df[strategy].sum() / 60) * strategy_config[strategy]["offpeak_price"]
    weighted_cost = (peak_cost * len(peak_df) + off_peak_cost * len(off_peak_df)) / (len(peak_df) + len(off_peak_df))

    return weighted_cost        

def calculate_electricity_price(df, scenarios, strategy_config):

    price_result = {}

    for scenario in scenarios:
        if scenario == "Uncontrolled" or scenario == "Random Start":
            print(scenario)
            print(df.head())
            print(strategy_config)
            price_result[scenario] = flat_price_fun(scenario, df, strategy_config)

        elif scenario == "Time of Use Immediate" or scenario == "Time of Use Random":
            price_result[scenario] = TOU_price_fun(scenario, df, strategy_config)

    print(price_result)
    return price_result
    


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


#with c2:
#    if st.button("Run Analysis 2",
#    type="primary" if st.session_state["analysis_mode"] == "analysis2" else "secondary", 
#    use_container_width=True
#    ):
#        st.session_state["analysis_mode"] = "analysis2"
#
#with c3:
#    if st.button("Run Analysis 3", 
#    type="primary" if st.session_state["analysis_mode"] == "analysis3" else "secondary", 
#    use_container_width=True
#    ):
#        st.session_state["analysis_mode"] = "analysis3"

mode = st.session_state["analysis_mode"]

if mode is None:
    st.info("Pick an analysis above.")
    st.stop()

mode = st.session_state.get("analysis_mode")

st.write(f"selected {mode}")

#==================

uncontrolled_str = "Uncontrolled"
TOU_imm_str = "Time of Use Immediate"
TOU_rand_str = "Time of Use Random"
rand_start_str = "Random Start"
peak_shave_BES_str = "Peak Shave With BES"

scenarios = st.multiselect(
    "Select scenarios to run",
    [uncontrolled_str, TOU_imm_str, TOU_rand_str, rand_start_str, peak_shave_BES_str],
    default=[uncontrolled_str],
)

if uncontrolled_str in scenarios:
    with st.expander("Uncontrolled inputs", expanded=True):
        flat_price = st.number_input("Electricity Price 1 ($/kWh)", min_value=0.0, value=0.15, step=0.01)

if any(s in scenarios for s in (TOU_imm_str, TOU_rand_str)):
    with st.expander("Time-of-use inputs", expanded=True):
        wraps_midnight = st.checkbox("Peak period crosses midnight", value=False)

        label = (
            "Peak window (hour of day)"
            if not wraps_midnight
            else "Off-peak window (hour of day)"
        )

        win_start, win_end = st.slider(
            label,
            0, 24,
            value=(16, 21),
            step=1
        )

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

    if not wraps_midnight:
        st.caption(f"Peak pricing from {win_start}:00 to {win_end}:00")
    else:
        st.caption(
            f"Peak pricing from 0:00-{win_start}:00 and "
            f"{win_end}:00-24:00"
    )

if rand_start_str in scenarios:
    with st.expander("Random start inputs", expanded=True):
        flat_price = st.number_input("Electricity Price 2 ($/kWh)", min_value=0.0, value=0.15, step=0.01)
        random_seed = st.number_input("Random Seed", min_value=0, value=0, step=1)

if peak_shave_BES_str in scenarios:
    with st.expander("Peak shaving with battery energy storage inputs"):
        init_soc = st.number_input("Initial State of Battery (%)", min_value=10, max_value=90, value=50, step=5)
        station_limit_kW = st.number_input("Peak Shave Limit (kW)", min_value=0, max_value=2000, value=1000, step=100)
        battery_kWh = st.number_input("Battery Size (kWh)", min_value=50, max_value=1000, value=150, step=50)

strategy_config = {}
for strategy in scenarios:
    strategy_config[strategy] = {}
    if strategy == uncontrolled_str:
        strategy_config[strategy]["flat_price"] = flat_price
    elif strategy == TOU_imm_str or strategy == TOU_rand_str:
        strategy_config[strategy]["wraps_midnight"] = wraps_midnight
        strategy_config[strategy]["win_start"] = win_start
        strategy_config[strategy]["win_end"] = win_end
        strategy_config[strategy]["peak_price"] = peak_price
        strategy_config[strategy]["offpeak_price"] = offpeak_price
    elif strategy == rand_start_str:
        strategy_config[strategy]["flat_price"] = flat_price
        strategy_config[strategy]["random_seed"] = random_seed
    elif strategy == peak_shave_BES_str:
        strategy_config[strategy]["init_soc"] = init_soc
        strategy_config[strategy]["station_limit_kW"] = station_limit_kW
        strategy_config[strategy]["battery_kWh"] = battery_kWh



# Run Caldera Here

time_col = "sim_time_hours"
all_power_profile = {}  # scenario -> Series

for strategy in scenarios:

    if strategy != peak_shave_BES_str:
        df = run_icm_sim(CE_data, SE_data, strategy, strategy_config[strategy])
    else:
        df = run_icm_sim(CE_data, SE_data, uncontrolled_str, strategy_config[uncontrolled_str])
        df[strategy] = run_bess_sim(df[uncontrolled_str], strategy_config[strategy])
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

# BESS implementation goes here

#
# align on time index and make wide dataframe: index=time, columns=scenarios
plot_df = pd.concat(all_power_profile.values(), axis=1).reset_index()

# Streamlit chart: multiple y columns on same plot
y_cols = [c for c in plot_df.columns if c != time_col]
st.line_chart(plot_df, x=time_col, y=y_cols)

show_optional_dataframe(
    checkbox_label="Show Result Data",
    subheader="Power Profile Result Data",
    df=plot_df,
)

price_result = calculate_electricity_price(plot_df, scenarios, strategy_config)


st.subheader("Total Electricity Cost by Control Strategy")

# Create 4 columns
cols = st.columns(4)

for i, (strategy, cost) in enumerate(price_result.items()):
    with cols[i % 4]:
        st.metric(
            label=strategy,
            value=f"${cost:,.2f}"
        )

st.subheader("Electricity Cost Comparison")

cost_df = pd.DataFrame.from_dict(
    price_result,
    orient="index",
    columns=["Total Cost ($)"]
)

col_left, col_mid, col_right = st.columns([2, 2, 2])

with col_mid:
    st.bar_chart(cost_df)

