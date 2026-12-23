# Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

### This is to be run from the context of the CalderaFleet directory.

import pandas as pd
import numpy
import sys
import os
import time
import json

# Import CDM
libs_dir_option_1 = os.path.join( "./", "libs" )
libs_dir_option_2 = os.path.join( "./extern/Caldera_CDM", "libs" )
if os.path.isdir( libs_dir_option_1 ):
    sys.path.insert( 1, libs_dir_option_1 )
if os.path.isdir( libs_dir_option_2 ):
    sys.path.insert( 1, libs_dir_option_2 )
from Caldera_CDM import CDM
from Caldera_CDM import SA_inputs
from Caldera_CDM import SE_type_inputs
from Caldera_CDM import CDM_global_inputs
from Caldera_CDM import SE_info
from Caldera_CDM import station_topology
from Caldera_CDM import station_usage_base
from Caldera_CDM import station_usage_base_inputs
from Caldera_CDM import station_usage_results
from Caldera_CDM import load_station_usage
from Caldera_CDM import station_usage
from Caldera_CDM import plugin_curve_data
from Caldera_CDM import time_series
from Caldera_CDM import CDM_output_data
from Caldera_CDM import CE_class_inputs
from Caldera_CDM import StationSortAlgorithm
from Caldera_CDM import agent_itin_additional_parameters
from Caldera_CDM import OSRM
from Caldera_CDM import osrm_data
from Caldera_CDM import agent_itin_inputs_for_ce_class


def run_CDM_test_run( inputs_dir,
                      outputs_dir,
                      charging_models_dir,
                      maps_dir,
                      maps_osrm_file_name,
                      simulation_length_days,
                      private_stations_file_name = "",
                      dire_soc_level = 0.07 ):

    ## -------------------------
    ##       OSRM Map
    ## -------------------------

    osrm_pointer, map_long_min, map_long_max, map_lat_min, map_lat_max = osrm_data.OSRM_factory( maps_dir, maps_osrm_file_name )
    osrmd = osrm_data( osrm_pointer, map_long_min, map_long_max, map_lat_min, map_lat_max )

    ## -------------------------
    ##   Additional parameters
    ## -------------------------
    station_pricing_scheme = "simpleC"

    ## -------------------------------------------------
    ##       agent_itin_additional_parameters
    ## -------------------------------------------------

    upper_dire_soc_level_when_evcharging_not_soon_available = \
        numpy.min([
            numpy.max([
                0.20,
                2*dire_soc_level
            ]),
            numpy.max([
                0.50,
                dire_soc_level
            ])
        ])
    
    additional_parameters_obj = agent_itin_additional_parameters(
        False,                                                           # target_less_than_max_SOC_for_fast_charge,
        0.95,                                                            # SOC_to_target_for_fast_charge,
        5,                                                               # agent_itin_max_n_stations_to_look_for
        StationSortAlgorithm.MinToMaxArcDistanceFromStationToPointB,     # station_options_sort_algorithm
        "itinerary_move_events_v2.csv",                                  # move_events_filename
        "itinerary_initial_socs_v2.csv",                                 # initial_soc_filename
        "itinerary_target_final_socs_v2.csv",                            # target_final_soc_filename
        "topology",                                                      # topology_dir_name
        private_stations_file_name,                                      # private_stations_file_name
        "station_usage",                                                 # station_usage_dir_name
        (False,""),                                                      # itineraries_dir_external_full_path
        "itineraries",                                                   # itineraries_dir_name
        "itin_caches",                                                   # itin_caches_dir_name
        0.05,                                                            # charge_event_min_net_soc_gain
        False,                                                           # use_special_wh_per_mile_scale_factor
        "default",                                                       # wh_per_mile_scale_factor_key
        {
            (True, "home"): 10.0,
            (False,"home"): 50.0,
            (True, "destination"): 10.0,
            (False,"destination"): 50.0,
            (True, "work"): 10.0,
            (False,"work"): 50.0
        },                                                               # scenario_key_to_range_buffer_miles_map
        {
            (True, "home"): dire_soc_level,
            (False,"home"): upper_dire_soc_level_when_evcharging_not_soon_available,
            (True, "destination"): dire_soc_level,
            (False,"destination"): upper_dire_soc_level_when_evcharging_not_soon_available,
            (True, "work"): dire_soc_level,
            (False,"work"): upper_dire_soc_level_when_evcharging_not_soon_available
        },                                                               # scenario_key_to_range_buffer_SOC_map
        {
            "home":        0.0,
            "work":        0.0,
            "destination": 0.0
        },                                                               # scenario_key_to_destination_charging_battery_level_threshold_miles_map
        {
            "home":        0.85,
            "work":        0.85,
            "destination": 0.85
        },                                                               # scenario_key_to_destination_charging_battery_level_threshold_SOC_map
        {
            "home":        1.0,
            "work":        1.0,
            "destination": 1.0
        }                                                                # scenario_key_to_destination_port_availability_probability_map
    )


    ## -------------------------------------------------
    ##       Data associated with each CE_class
    ## -------------------------------------------------

    global_inputs_file_path = os.path.join(inputs_dir,"global.json")
    with open(global_inputs_file_path, "r") as f:
        global_inputs_data = json.load(f)
        list_of_CE_class_names = global_inputs_data["CE_classes_to_load"]
    all_ceclasses_agent_itineraries_reserve_count = 10000000
    ceclassname_to_agent_itin_inputs_map = dict()
    for ceclassname in list_of_CE_class_names:
        aiifcec = agent_itin_inputs_for_ce_class(
            osrmd,                                                                              # const osrm_data osrmd,
            int(0.5 * all_ceclasses_agent_itineraries_reserve_count),                           # int agent_itineraries_reserve_count,
            0.25,                                                                               # float dwell_start_end_dist_difference_tolerance_miles,
            1.0,                                                                                # double remembers_to_plug_in_probability
            True,   # <-------------------------------------------------------------------->    # bool use_scheduled_charging,
            False,                                                                              # bool merge_itinerary_homes_into_one_at_init,
            False,                                                                              # bool merge_itinerary_works_into_one_at_init,
            ("phev" in ceclassname)                                                             # bool is_phev
        );
        ceclassname_to_agent_itin_inputs_map[ceclassname] = aiifcec


    ## ----------------------
    ## Create the CDM object.
    ## ----------------------
    CDM_obj = CDM( inputs_dir, ceclassname_to_agent_itin_inputs_map, additional_parameters_obj, station_pricing_scheme )



    ## ----------------------
    ## Run the simulation
    ## ----------------------
    WRITE_USER_READABLE_ITINERARIES_TO_FILE_BEFORE_SIM = True
    WRITE_USER_READABLE_ITINERARIES_TO_FILE_AFTER_SIM = True
    CDM.run_agent_itineraries_simulation( CDM_obj,
                                          inputs_dir,
                                          outputs_dir,
                                          simulation_length_days,
                                          WRITE_USER_READABLE_ITINERARIES_TO_FILE_BEFORE_SIM,
                                          WRITE_USER_READABLE_ITINERARIES_TO_FILE_AFTER_SIM )

    print("Finished.")




    ##
    ##

