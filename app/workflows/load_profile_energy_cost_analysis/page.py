import streamlit as st
from pathlib import Path
import sys
import uuid
import pandas as pd
import altair as alt
import plotly.graph_objects as go
#import matplotlib.pyplot as plt

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.workflows.load_profile_energy_cost_analysis.icm import run_icm_sim
from app.ui_helpers import (
    inject_button_styles,
    load_csv,
    render_logo,
    show_optional_dataframe,
    upload_csv_section,
)

from app.workflows.load_profile_energy_cost_analysis.bess import run_bess_sim
from app.workflows.load_profile_energy_cost_analysis.cost_functions import (
    calculate_electricity_price,
)

LOGO_PATH = PROJECT_ROOT / "assets" / "CALDERACDM_Logo_Horz.jpg"

if( "pageICM_session_state" not in st.session_state ):
    st.session_state.pageICM_session_state = dict()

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

st.title("Station Power Demand Profile and Energy Cost Analysis")
st.text("Follow instructions in the sidebar on the left to begin.")

st.set_page_config(
    page_title="CalderaFleet",
    page_icon=LOGO_PATH,
    layout="wide",
    initial_sidebar_state="expanded",
)
with st.sidebar:
    st.header("Input Upload")
    st.caption("Upload required files and validate before configuring strategies.")

    SE_uploaded_path = upload_csv_section(
        title="Supply Equipment file ('SE_ICM.csv')",
        label="Upload Supply Equipments Data",
        help_text="Supply Equipments are chargers to which electric vehicles connect to charge.",
        run_dir=st.session_state.icm_run_dir,
        uploaded_label_prefix="SE",
    )

    CE_uploaded_path = upload_csv_section(
        title="Dwell Events file ('CE_ICM.csv')",
        label="Upload Dwell Events",
        help_text="Dwell Events are when the EV is parked next to a charger",
        run_dir=st.session_state.icm_run_dir,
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
    st.divider()

st.success("Data loaded and validated.")
st.caption(
    f"Supply Equipments: {len(SE_data):,} rows | "
    f"Dwell Events: {len(CE_data):,} rows"
)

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
                "Capacity price ($/kW)",
                min_value=0.0,
                value=10.0,
                step=0.5
            )
        config[demand_charge_price_str]["energy_price"] = energy_price
        config[demand_charge_price_str]["capacity_price"] = capacity_price

    st.divider()
    st.subheader("Select Charging Strategy")
    st.caption("Pick one or more strategies to compare under the selected cost structure.")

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

    scenarios = st.multiselect(
        "What charging strategies do you want to include?",
        [uncontrolled_str, TOU_imm_str, TOU_rand_str, rand_start_str, peak_shave_BES_str],
        default=recommended_scenarios_by_cost_structure[cost_structure],
    )

    if cost_structure == TOU_price_str or TOU_rand_str in scenarios or TOU_imm_str in scenarios:

        config["TOU_window_inputs"] = {}
        with st.expander("Time-of-use window inputs", expanded=True):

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

            if not wraps_midnight:
                st.caption(f"Peak pricing from {win_start}:00 to {win_end}:00")
            else:
                st.caption(
                    f"Peak pricing from 0:00-{win_start}:00 and "
                    f"{win_end}:00-24:00"
                )

        config["TOU_window_inputs"]["wraps_midnight"] = wraps_midnight
        config["TOU_window_inputs"]["win_start"] = win_start
        config["TOU_window_inputs"]["win_end"] = win_end


    if rand_start_str in scenarios or TOU_rand_str in scenarios:

        with st.expander("Provide random seed for stochastic strategies", expanded=True):
            random_seed = st.number_input("Random Seed", min_value=0, value=0, step=1)
        config["random_seed"] = random_seed

    if peak_shave_BES_str in scenarios:
        config["battery_inputs"] = {}
        with st.expander("Provide battery parameter", expanded=True):
            init_soc = st.number_input("Initial State of Battery (%)", min_value=10, max_value=90, value=50, step=5)
            station_limit_kW = st.number_input("Peak Shave Limit (kW)", min_value=0, max_value=2000, value=15, step=5)
            battery_kWh = st.number_input("Battery Size (kWh)", min_value=50, max_value=1000, value=150, step=50)

        config["battery_inputs"]["init_soc"] = init_soc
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
    st.session_state.pageICM_session_state.clear()
    st.rerun()


# Run Caldera Here

if "last_run_plot_df" not in st.session_state.pageICM_session_state:
    st.session_state.pageICM_session_state["last_run_plot_df"] = None
if "last_run_price_result" not in st.session_state.pageICM_session_state:
    st.session_state.pageICM_session_state["last_run_price_result"] = None
if "last_run_signature" not in st.session_state.pageICM_session_state:
    st.session_state.pageICM_session_state["last_run_signature"] = None

time_col = "sim_time_hours"
current_run_signature = repr(
    {
        "cost_structure": cost_structure,
        "scenarios": scenarios,
        "config": config,
    }
)

st.subheader("Current Configuration")
summary_lines = [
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
        f"Capacity \\${config[demand_charge_price_str]['capacity_price']:.2f}/kW"
    )

if "TOU_window_inputs" in config:
    summary_lines.append(
        f"TOU Window: {config['TOU_window_inputs']['win_start']}:00 to {config['TOU_window_inputs']['win_end']}:00 "
        f"(crosses midnight: {config['TOU_window_inputs']['wraps_midnight']})"
    )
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
                df = run_icm_sim(CE_data, SE_data, strategy, config)
            else:
                df = run_icm_sim(CE_data, SE_data, uncontrolled_str, config)
                df[strategy] = run_bess_sim(df[uncontrolled_str], config)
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

        #
        # align on time index and make wide dataframe: index=time, columns=scenarios
        plot_df = pd.concat(all_power_profile.values(), axis=1).reset_index()

    with st.spinner("Calculating costs..."):
        price_result = calculate_electricity_price(plot_df, scenarios, config)

    st.session_state.pageICM_session_state["last_run_plot_df"] = plot_df
    st.session_state.pageICM_session_state["last_run_price_result"] = price_result
    st.session_state.pageICM_session_state["last_run_signature"] = current_run_signature

if st.session_state.pageICM_session_state["last_run_plot_df"] is None or st.session_state.pageICM_session_state["last_run_price_result"] is None:
    st.info("Set your inputs in the sidebar, then click Run Simulation.")
    st.stop()

if st.session_state.pageICM_session_state["last_run_signature"] != current_run_signature:
    st.info("Inputs changed. Click Run Simulation to refresh results.")

plot_df = st.session_state.pageICM_session_state["last_run_plot_df"]
price_result = st.session_state.pageICM_session_state["last_run_price_result"]

# Streamlit chart: multiple y columns on same plot
st.subheader("Power Profile")
y_cols = [c for c in plot_df.columns if c != time_col]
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
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No power profile lines available to plot.")

show_optional_dataframe(
    checkbox_label="Show Result Data",
    subheader="Power Profile Result Data",
    df=plot_df,
)


st.subheader("Total Electricity Cost by Control Strategy")

# Create 4 columns
cols = st.columns(4)

for i, (strategy, cost) in enumerate(price_result.items()):
    with cols[i % 4]:
        st.metric(
            label=strategy,
            value=f"${cost:,.2f}"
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
