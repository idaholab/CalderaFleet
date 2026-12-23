# Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

import streamlit as st
from pathlib import Path
import sys
import tempfile
import uuid
import pandas as pd
import plotly.graph_objects as go
import os
import numpy
import re
import subprocess
import json

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.ui_helpers import (
    LOGO_PATH,
    set_initial_global_variables_in_session_state,
    inject_button_styles,
    load_csv,
    render_logo,
    show_optional_dataframe,
    upload_csv_section,
    generate_user_available_maps_set,
    generate_user_available_osm_pbf_set
)

st.set_page_config(
    page_title="CalderaFleet",
    page_icon=LOGO_PATH,
    layout="wide",
)

set_initial_global_variables_in_session_state()

inject_button_styles()
render_logo(LOGO_PATH)

def back_to_top_of_maps_page():
    keys_that_persist = set([])
    for key in list(st.session_state.pageMAPS_session_state.keys()):
        if( not (key in keys_that_persist) ):
            del st.session_state.pageMAPS_session_state[key]

home_col, goback_col, _ = st.columns((1, 1, 5))
with home_col:
    try:
        if st.button(
                "Back to Home",
                icon=":material/home:",
                key="back_to_home_00",
            ):
            st.switch_page("home.py")
    except Exception:
        st.caption("Home navigation is available when this workflow is opened from the main app.")
with goback_col:
    if( st.button("Go Back", icon=":material/arrow_back:", key="go_back_button_0322") ):
        cdmpage_workflow = st.session_state.workflows_dict["cdm_analysis"]
        back_to_top_of_maps_page()
        st.session_state["selected_workflow"] = cdmpage_workflow["key"]
        st.switch_page(cdmpage_workflow["target_page"])


###
#######
###############
st.title("Preparing Maps")



###                      ###
###                      ###
###        ######        ###
###      ###    ###      ###
############    ############
############    ############
###      ###    ###      ###
###        ######        ###
###                      ###
###                      ###
            ####
            ####
         ##########
           ######
             ##

st.markdown("#### User Maps Currently In Mounted Maps Directory:")
osmpbf_options_set, full_path_osmpbf_options_set = generate_user_available_osm_pbf_set( st.session_state.maps_dir )
map_options_set, full_path_map_options_set = generate_user_available_maps_set( st.session_state.maps_dir )
pix_height = int(
    numpy.min(
        [
            int(
                numpy.max(
                    [
                        int(30*(len(full_path_osmpbf_options_set)+len(full_path_map_options_set))),
                        70
                    ]
                )
            ),
            200
        ]
    )
)
with st.container(height=pix_height):  # height in pixels
    items_list = []
    for item in full_path_osmpbf_options_set:
        items_list.append(item)
    for item in full_path_map_options_set:
        items_list.append(item)
    items_list.sort()
    for item in items_list:
        st.write(item)

st.info("The mounted maps directory is shared between the CalderaFleet "
        "docker container and the user's file system. The path to this directory "
        "was selected at installation time.\n\n"
        ""
        "After downloading maps data, this directory allows the user to store these potentially large "
        "data files in a place the user controls (outside the docker container's filesystem), "
        "while simultaneously allowing the CalderaFleet software to access these files.")

             ##
           ######
         ##########
            ####
            ####
###                      ###
###                      ###
###        ######        ###
###      ###    ###      ###
############    ############
############    ############
###      ###    ###      ###
###        ######        ###
###                      ###
###                      ###





###
#######
###############

st.divider()
st.title("Preparing Maps")
st.write("The process for preparing maps for CalderaFleet will be as follows:")
st.write("(1) You will download a map for a particular region, usually for a state or for a quadrant of the United States.")
st.write("(2) A sub-region will be defined and processed to generate routing data. "
         "You will define a bounding box by specifying the minimum and maximum "
         "latitude and longitude within the downloaded map. The sub-region will be given a "
         "name and will be used for the CalderaFleet simulations.")
st.divider()
st.title("Step 1: Downloading Maps Data")
st.subheader("Option 1: Press a button to download the map for a region of the United States")
st.write("Download an Open Street Maps '.osm.pbf' file by pressing one of the buttons below.")
st.write("If you push one of these buttons, the '.osm.pbf' file will be downloaded and placed in the mounted maps directory automatically.")
st.info("This could take several minutes depending on your internet connection speed.")

# wget https://download.geofabrik.de/north-america/us-midwest-latest.osm.pbf
# wget https://download.geofabrik.de/north-america/us-northeast-latest.osm.pbf
# wget https://download.geofabrik.de/north-america/us-pacific-latest.osm.pbf
# wget https://download.geofabrik.de/north-america/us-south-latest.osm.pbf
# wget https://download.geofabrik.de/north-america/us-west-latest.osm.pbf
# 
# US Midwest            [.osm.pbf]	(2.3 GB)
# US Northeast	      [.osm.pbf]	(1.6 GB)
# US Pacific	          [.osm.pbf]	(161 MB)
# US South	          [.osm.pbf]	(3.8 GB)
# US West	              [.osm.pbf]	(3.1 GB)

# Example:
# wget -P ~/bobs_files/for_yesterday/ https://example.com/file.zip

path_to_maps_folder = st.session_state.maps_dir
command_us_midwest =   ["wget", "-P", str(path_to_maps_folder), "https://download.geofabrik.de/north-america/us-midwest-latest.osm.pbf"]
command_us_northeast = ["wget", "-P", str(path_to_maps_folder), "https://download.geofabrik.de/north-america/us-northeast-latest.osm.pbf"]
command_us_pacific =   ["wget", "-P", str(path_to_maps_folder), "https://download.geofabrik.de/north-america/us-pacific-latest.osm.pbf"]
command_us_south =     ["wget", "-P", str(path_to_maps_folder), "https://download.geofabrik.de/north-america/us-south-latest.osm.pbf"]
command_us_west =      ["wget", "-P", str(path_to_maps_folder), "https://download.geofabrik.de/north-america/us-west-latest.osm.pbf"]

if st.button("Download map for US Midwest (2.3 GB)"):
    print( " ".join(command_us_midwest) )
    result_us_midwest = subprocess.run(command_us_midwest)
    print("Done. Result: "+str(result_us_midwest))
    
if st.button("Download map for US Northeast (1.6 GB)"):
    print( " ".join(command_us_northeast) )
    result_us_midwest = subprocess.run(command_us_northeast)
    print("Done. Result: "+str(result_us_midwest))

if st.button("Download map for US Pacific (161 MB)"):
    print( " ".join(command_us_pacific) )
    result_us_pacific = subprocess.run(command_us_pacific)
    print("Done. Result: "+str(result_us_pacific))

if st.button("Download map for US South (3.8 GB)"):
    print( " ".join(command_us_south) )
    result_us_south = subprocess.run(command_us_south)
    print("Done. Result: "+str(command_us_south))

if st.button("Download map for US West (3.1 GB)"):
    print( " ".join(command_us_west) )
    result_us_west = subprocess.run(command_us_west)
    print("Done. Result: "+str(result_us_west))

###############
#######
###

st.subheader(
    "Option 2: For a more specific or localized map (e.g. for a particular state), download the corresponding Open Street Maps '.osm.pbf' file from: http://download.geofabrik.de/ "
)
st.write("If this option is used, you will need to use your computer's file sytem to place the downloaded '.osm.pbf' file in the mounted maps directory manually.")

st.subheader(
    "Once the file is downloaded and placed in the mounted maps directory, push the 'refresh dropdown' button and " \
    "then select the '.osm.pbf' file you wish to process from the dropdown."
)

col1, col2 = st.columns(2, gap="small")
with col1:
    ## Loading all the map options from the maps folder and put here.
    osmpbf_options_set, full_path_osmpbf_options_set = generate_user_available_osm_pbf_set( st.session_state.maps_dir )
    no_selection_str = "** None Available **"
    if( len(osmpbf_options_set) == 0 ):
        osmpbf_options = [no_selection_str]
    else:
        osmpbf_options = list(osmpbf_options_set)

    ## Making a selection box for the user to select the map option.
    osmpbf_file_name = st.selectbox(
        "Select an .osm.pbf file:",
        osmpbf_options,
        index=0  # default index
    )
with col2:
    if st.button("Refresh dropdown"):
        pass

if( osmpbf_file_name != no_selection_str ):
    ### Move forward from here.
    st.write("File selected: ",osmpbf_file_name)

    if st.button("Select File For Processing"):
        st.session_state.pageMAPS_session_state["osmpbf_file_name"] = osmpbf_file_name

    st.subheader( "Once your map file is selected, press the 'Select File For Processing' button." )

    if "osmpbf_file_name" in st.session_state.pageMAPS_session_state:

        print("[2] osmpbf_file_name in st.session_state.pageMAPS_session_state: ", ("osmpbf_file_name" in st.session_state.pageMAPS_session_state) )
        print("[2] len(st.session_state.pageMAPS_session_state): ",len(st.session_state.pageMAPS_session_state) )

        st.divider()
        st.title("Step 2: Processing Map to Generate Routing Data for a Sub-Region")

        st.write("Please define a bounding box that contains the area of interest (where the routes will be) "
                 "by specifying the minimum and maximum latitude and longitude of the bounding box.")
        st.info("The bounding box must be completely contained within the downloaded map area.")
        st.write("**Tip: Open the Google Maps webpage in a different tab to more easily determine the correct values of latitude and longitude: [http://www.google.com/maps](http://www.google.com/maps)**")

        st.divider()

        # Four numeric text boxes (actually numeric inputs)
        lat_min = st.number_input("Enter MINIMUM Latitude (horizontal line furthest South). Enter number between -179 and 179.", min_value=-179.1, max_value=179.1, value=0.0, step=0.001, format="%.3f")
        lat_max = st.number_input("Enter MAXIMUM Latitude (horizontal line furthest North). Enter number between -179 and 179.", min_value=-179.1, max_value=179.1, value=0.0, step=0.001, format="%.3f")
        lon_min = st.number_input("Enter MINIMUM Longitude (vertical line furthest West). Enter number between -179.999 and 180.000.", min_value=-179.999, max_value=180.000, value=0.0, step=0.001, format="%.3f")
        lon_max = st.number_input("Enter MAXIMUM Longitude (vertical line furthest East). Enter number between -179.999 and 180.000.", min_value=-179.999, max_value=180.000, value=0.0, step=0.001, format="%.3f")

        st.write("Please enter a name for this sub-region box (one word, no spaces, only letters, numbers, and underscores, and the first character must be a letter):")
        region_name = st.text_input("Name for sub-region")

        if( lat_min < lat_max and lon_min < lon_max ):
            st.session_state.pageMAPS_session_state["lat_min_str"] = str(lat_min)
            st.session_state.pageMAPS_session_state["lat_max_str"] = str(lat_max)
            st.session_state.pageMAPS_session_state["lon_min_str"] = str(lon_min)
            st.session_state.pageMAPS_session_state["lon_max_str"] = str(lon_max)
            st.success("✅  Valid latitude and longitude limits.")
        else:
            st.error("ERROR: Maximum latitude must be greater than minimum latitude, and maximum longitude must be greater than minimum longitude.")
            if "lat_min_str" in st.session_state.pageMAPS_session_state:
                del st.session_state.pageMAPS_session_state["lat_min_str"]
            if "lat_max_str" in st.session_state.pageMAPS_session_state:
                del st.session_state.pageMAPS_session_state["lat_max_str"]
            if "lon_min_str" in st.session_state.pageMAPS_session_state:
                del st.session_state.pageMAPS_session_state["lon_min_str"]
            if "lon_max_str" in st.session_state.pageMAPS_session_state:
                del st.session_state.pageMAPS_session_state["lon_max_str"]
            st.stop()

        pattern = r"^[A-Za-z][A-Za-z0-9_]*$"
        if region_name:
            if re.match(pattern, region_name):
                st.success("Valid name ✅")
                st.session_state.pageMAPS_session_state["region_name"] = region_name
            else:
                st.error(
                    "Invalid sub-region name. Use only letters, numbers, and underscores.\n"
                    "Must start with a letter and cannot contain spaces."
                )
                if "region_name" in st.session_state.pageMAPS_session_state:
                    del st.session_state.pageMAPS_session_state["region_name"]



        if( "region_name" in st.session_state.pageMAPS_session_state \
                    and "lat_min_str" in st.session_state.pageMAPS_session_state \
                    and "lat_max_str" in st.session_state.pageMAPS_session_state \
                    and "lon_min_str" in st.session_state.pageMAPS_session_state \
                    and "lon_max_str" in st.session_state.pageMAPS_session_state ):

            if st.button("Next"):
                st.session_state.pageMAPS_session_state["done_with_region_box_and_name"] = True

            if( "done_with_region_box_and_name" in st.session_state.pageMAPS_session_state ):

                if( "done_running_osrm_commands" not in st.session_state.pageMAPS_session_state or \
                    (not st.session_state.pageMAPS_session_state["done_running_osrm_commands"]) ):

                    st.write("Running the commands to generate the maps data...")
                    st.info("If the map is large, this process may take several minutes to complete.")
                    st.info("If processing a large portion of a large map please ensure you are running the docker container "
                            "in a mode that grants docker a sufficient amount of RAM. See the documentation for more information.")

                    ###
                    ### Ok, now run the commands to generate the maps data.
                    ###

                    ## Running from within the Docker container:
                    path_to_maps_folder = st.session_state.maps_dir
                    path_to_osrm_vehicle_profiles_folder = "/app/CalderaFleet/osrm-backend/profiles"
                    osrm_vehicle_profile_filename = "car.lua"
                    original_osm_pbf_file_name = st.session_state.pageMAPS_session_state["osmpbf_file_name"]
                    new_map_base_name = st.session_state.pageMAPS_session_state["region_name"]

                    full_path_to_new_osm_base_name = str( Path(path_to_maps_folder) / new_map_base_name )
                    full_path_to_original_osm_pbf_file = str( Path(path_to_maps_folder) / original_osm_pbf_file_name )
                    full_path_to_osrm_vehicle_profile_file = str( Path(path_to_osrm_vehicle_profiles_folder) / osrm_vehicle_profile_filename )

                    print("")
                    print("")
                    print(" path_to_maps_folder:                      ", path_to_maps_folder )
                    print(" path_to_osrm_vehicle_profiles_folder:     ", path_to_osrm_vehicle_profiles_folder )
                    print(" osrm_vehicle_profile_filename:            ", osrm_vehicle_profile_filename )
                    print(" original_osm_pbf_file_name:               ", original_osm_pbf_file_name )
                    print(" new_map_base_name:                        ", new_map_base_name )
                    print("")
                    print("")

                    ## Run:     osmium extract -b -123.1,49.2,-122.5,49.3 -o output.osm input.osm.pbf
                    ## Run:     osrm-extract path/to/virginia-latest.osm -p path/to/osrm-backend/profiles/car.lua
                    ## Run:     osrm-contract "path/to/virginia-latest"
                    minmaxlonlat_parameter_string = str(lon_min)+","+str(lat_min)+","+str(lon_max)+","+str(lat_max)

                    command0 = ["echo","Running the commands to generate the maps data..."]
                    command1 = ["osmium", "extract", "-b", minmaxlonlat_parameter_string, "-o", full_path_to_new_osm_base_name+".osm", full_path_to_original_osm_pbf_file]
                    command2 = ["osrm-extract",full_path_to_new_osm_base_name+".osm","-p",full_path_to_osrm_vehicle_profile_file]
                    command3 = ["osrm-contract","\""+full_path_to_new_osm_base_name+"\""]
                    command4 = ["echo","Done processing map data."]

                    print( " ".join(command0) )
                    result0 = subprocess.run(command0)

                    print( " ".join(command1) )
                    result1 = subprocess.run(command1)

                    print( " ".join(command2) )
                    result2 = subprocess.run(command2)

                    print( " ".join(command3) )
                    result3 = subprocess.run(command3)
                    
                    print( " ".join(command4) )
                    result4 = subprocess.run(command4)

                    #####
                    ### Making the utah.osrm.valid_square.json file
                    #####
                    valid_square_dict = dict({
                        "long_min": lon_min,
                        "long_max": lon_max,
                        "lat_min": lat_min,
                        "lat_max": lat_max,
                        "comment": new_map_base_name+".osm"
                    })
                    json_path = Path(path_to_maps_folder) / str(new_map_base_name+".osrm.valid_square.json")
                    with open(json_path, "w") as f:
                        json.dump(valid_square_dict, f, indent=4)
                
                    st.session_state.pageMAPS_session_state["done_running_osrm_commands"] = True
                    
                    if result1.returncode == 0 and result2.returncode == 0 and result3.returncode == 0:
                        st.success("Success")
                    else:
                        st.error("Error: Some map-processing commands failed.")
                        if( result1.returncode != 0 ):
                            st.error("The '"+command1[0]+f"' command failed with code {result1.returncode}")
                        if( result2.returncode != 0 ):
                            st.error("The '"+command2[0]+f"' command failed with code {result2.returncode}")
                        if( result3.returncode != 0 ):
                            st.error("The '"+command3[0]+f"' command failed with code {result3.returncode}")
                        st.error("NOTE: The most common reasons for a map-processing failure are: (1) the selected box fell outside the "
                                "downloaded map's area, and (2) your system didn't have enough memory to complete the process. "
                                "Please evaluate your particular case and try again.")

                st.write("Done.")
                
                if( st.button("Load Another Map", on_click=back_to_top_of_maps_page) ):
                    st.rerun()

                workflow = st.session_state.workflows_dict["cdm_analysis"]
                if st.button(
                    "Done",
                    key=f"workflow_button_{workflow['key']}"+"_on_maps_page"
                ):
                    back_to_top_of_maps_page()
                    st.session_state["selected_workflow"] = workflow["key"]
                    st.switch_page(workflow["target_page"])
                    

