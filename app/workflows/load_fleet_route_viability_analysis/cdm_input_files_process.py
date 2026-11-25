# Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

from pathlib import Path
import sys
import tempfile
import uuid
import pandas as pd
import os
import shutil
import numpy
import math
import json








######
######
######
######
######
######
#  global.json
def create_global_json_file( cdm_inputs_dir, ce_class_names_list, timestep_selection_sec, evsetype_to_level_map ):
    global_json_dict = dict()
    global_json_dict["simulation_timestep_sec"] = timestep_selection_sec
    global_json_dict["simulation_start_unix_time"] = 0
    global_json_dict["Mon_at_midnight_unix_time"] = 0
    global_json_dict["is_weekly_not_daily_cycle"] = True
    global_json_dict["bid_forecast_horizon_hrs"] = 24
    global_json_dict["seed"] = 53
    global_json_dict["CE_classes_to_load"] = []
    for ceclassname in ce_class_names_list:
         global_json_dict["CE_classes_to_load"].append(ceclassname)
    global_json_dict["station_agent_inputs"] = dict({
        "min_time_gap_between_CE_sec": 45,
        "send_CEs_to_ICM_lead_time_sec": 300
    })
    global_json_dict["SE_type_inputs"] = dict()
    for evsetype in evsetype_to_level_map:
        is_AC = ( evsetype_to_level_map[evsetype] == "L1" or evsetype_to_level_map[evsetype] == "L2" )
        global_json_dict["SE_type_inputs"][evsetype] = dict({
            "CE_bid_time_step_sec": 300,
            "rank_CE_bid__num_subbins_in_each_bid_time_step": 5,
            "rank_CE_bid__num_subbins_in_each_kWh_time_step": 5,
            "rank_CE_bid__end_charge_profile_as_ratio_of_peak": 0.5,
            "rank_CE_bid__end_max_charge_time_multiplier_start_soc_PkW": 0.7,
            "rank_CE_bid__end_average_charge_power_multiplier_start_soc_PkW": 0.7,
            "rank_CE_bid__use_acE_not_dcE": is_AC,
            "rank_CE_bid__use_P1_not_P2_for_dc": False
        })
    with open( os.path.join( cdm_inputs_dir, "global.json" ), 'w') as json_file:
        json.dump(global_json_dict, json_file, indent=4)







######
######
######
######
######
######
# CBM files
def create_CBM_files( cdm_inputs_dir, source_CBM_dir_path ):
    source_dir = source_CBM_dir_path
    destination_dir = os.path.join( cdm_inputs_dir, "CBM", "general_CBM" )
    shutil.copytree(source_dir, destination_dir, dirs_exist_ok=True)







######
######
######
######
######
######
# Costs files
def create_costs_files( cdm_inputs_dir, evsetypes_to_level_map ):
        ### For now I'm hard-coding these.
        cost_of_time_when_driving_usd_per_min = 1.00
        cost_of_wear_and_tear_usd_per_mile = 0.05
        cost_of_extra_inconvenience_usd_per_min = 0.25
        LB__cost_per_min_usd = 0.05 + 25.00 ### <--- Adding extra cost-per-minute to incentivize departing 
                                            ###      public chargers as soon as sufficient charge is reached.
        LB__cost_per_kWh_usd = 0.10
        LB__connection_cost_usd = 0.00
        UB__cost_per_min_usd = 1.00 + 25.00 ### <--- Adding extra cost-per-minute to incentivize departing 
                                            ###      public chargers as soon as sufficient charge is reached.
        UB__cost_per_kWh_usd = 2.00
        UB__connection_cost_usd = 5.00
        additional_fixed_cost_usd = 1.0
        power_limit_kW = 9000.0
        costs_dir = os.path.join( cdm_inputs_dir, "costs" )
        os.makedirs(costs_dir, exist_ok=True)
        
        #####
        #####
        ## Writing 'ceclasses_overhead_costs.csv'
        data = {
            "CE_class": [],
            "cost_of_time_when_driving_usd_per_min": [],
            "cost_of_wear_and_tear_usd_per_mile": [],
            "cost_of_extra_inconvenience_usd_per_min": []
        }
        col_titles = [
            "CE_class",
            "cost_of_time_when_driving_usd_per_min",
            "cost_of_wear_and_tear_usd_per_mile",
            "cost_of_extra_inconvenience_usd_per_min"
        ]
        data["CE_class"].append("Default")
        data["cost_of_time_when_driving_usd_per_min"].append(cost_of_time_when_driving_usd_per_min)
        data["cost_of_wear_and_tear_usd_per_mile"].append(cost_of_wear_and_tear_usd_per_mile)
        data["cost_of_extra_inconvenience_usd_per_min"].append(cost_of_extra_inconvenience_usd_per_min)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"ceclasses_overhead_costs.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'evse_costs_simpleA.csv'
        data = {
            "EVSE_type": [],
            "cost_per_min_usd": [],
            "cost_per_kWh_usd": [],
            "connection_cost_usd": []
        }
        col_titles = [
            "EVSE_type",
            "cost_per_min_usd",
            "cost_per_kWh_usd",
            "connection_cost_usd"
        ]
        for evsetype in evsetypes_to_level_map:
            data["EVSE_type"].append(evsetype)
            data["cost_per_min_usd"].append(UB__cost_per_min_usd)
            data["cost_per_kWh_usd"].append(UB__cost_per_kWh_usd)
            data["connection_cost_usd"].append(UB__connection_cost_usd)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"evse_costs_simpleA.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'evse_costs_simpleB_lower_bound.csv'
        data = {
            "EVSE_type": [],
            "cost_per_min_usd": [],
            "cost_per_kWh_usd": [],
            "connection_cost_usd": []
        }
        col_titles = [
            "EVSE_type",
            "cost_per_min_usd",
            "cost_per_kWh_usd",
            "connection_cost_usd"
        ]
        for evsetype in evsetypes_to_level_map:
            data["EVSE_type"].append(evsetype)
            data["cost_per_min_usd"].append(LB__cost_per_min_usd)
            data["cost_per_kWh_usd"].append(LB__cost_per_kWh_usd)
            data["connection_cost_usd"].append(LB__connection_cost_usd)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"evse_costs_simpleB_lower_bound.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'evse_costs_simpleB_upper_bound.csv'
        data = {
            "EVSE_type": [],
            "cost_per_min_usd": [],
            "cost_per_kWh_usd": [],
            "connection_cost_usd": []
        }
        col_titles = [
            "EVSE_type",
            "cost_per_min_usd",
            "cost_per_kWh_usd",
            "connection_cost_usd"
        ]
        for evsetype in evsetypes_to_level_map:
            data["EVSE_type"].append(evsetype)
            data["cost_per_min_usd"].append(UB__cost_per_min_usd)
            data["cost_per_kWh_usd"].append(UB__cost_per_kWh_usd)
            data["connection_cost_usd"].append(UB__connection_cost_usd)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"evse_costs_simpleB_upper_bound.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'evse_costs_simpleC_lower_bound.csv'
        data = {
            "EVSE_type": [],
            "cost_per_min_usd": [],
            "cost_per_kWh_usd": [],
            "connection_cost_usd": []
        }
        col_titles = [
            "EVSE_type",
            "cost_per_min_usd",
            "cost_per_kWh_usd",
            "connection_cost_usd"
        ]
        for evsetype in evsetypes_to_level_map:
            data["EVSE_type"].append(evsetype)
            data["cost_per_min_usd"].append(LB__cost_per_min_usd)
            data["cost_per_kWh_usd"].append(LB__cost_per_kWh_usd)
            data["connection_cost_usd"].append(LB__connection_cost_usd)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"evse_costs_simpleC_lower_bound.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'evse_costs_simpleC_upper_bound.csv'
        data = {
            "EVSE_type": [],
            "cost_per_min_usd": [],
            "cost_per_kWh_usd": [],
            "connection_cost_usd": []
        }
        col_titles = [
            "EVSE_type",
            "cost_per_min_usd",
            "cost_per_kWh_usd",
            "connection_cost_usd"
        ]
        for evsetype in evsetypes_to_level_map:
            data["EVSE_type"].append(evsetype)
            data["cost_per_min_usd"].append(UB__cost_per_min_usd)
            data["cost_per_kWh_usd"].append(UB__cost_per_kWh_usd)
            data["connection_cost_usd"].append(UB__connection_cost_usd)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"evse_costs_simpleC_upper_bound.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'station_overhead_costs.csv'
        #station_id,additional_fixed_cost_usd
        #-1,1.0
        data = {
            "station_id": [],
            "additional_fixed_cost_usd": []
        }
        col_titles = [
            "station_id",
            "additional_fixed_cost_usd"
        ]
        data["station_id"].append(-1)
        data["additional_fixed_cost_usd"].append(additional_fixed_cost_usd)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"station_overhead_costs.csv"), index=False)
        
        
        #####
        #####
        ## Writing 'station_power_limits_simpleC.csv'
        #station_id,power_limit_kW
        #-1,3000.0
        data = {
            "station_id": [],
            "power_limit_kW": []
        }
        col_titles = [
            "station_id",
            "power_limit_kW"
        ]
        data["station_id"].append(-1)
        data["power_limit_kW"].append(power_limit_kW)
        df = pd.DataFrame.from_dict(data)
        df = df.reindex(columns=col_titles)
        df.to_csv(os.path.join(costs_dir,"station_power_limits_simpleC.csv"), index=False)










######
######
######
######
######
######
# Station Usage files
def create_station_usage_files( cdm_inputs_dir, station_ids_array, ce_class_to_id_map, evsetypes_to_level_map ):
    write_to_dir = os.path.join( cdm_inputs_dir, "station_usage", "LD_HPC" )
    os.makedirs(write_to_dir, exist_ok=True)
    
    #####
    #####
    ## Writing 'station_usage_base.csv'
    station_usage_base_file = os.path.join( write_to_dir, "station_usage_base.csv" )
    with open(station_usage_base_file, 'w') as f:
        f.write("Mon_at_midnight_offset_sec,0,,,\n")
        f.write("time_slice_gap_sec,21600,,,\n")
        f.write("station_ids,Base Usage Data,,,\n")
        for i in station_ids_array:
            f.write(str(i))
            for j in range(0,28):
                f.write(",1")
            f.write("\n")
    
    #####
    #####
    ## Writing 'station_usage_results.json'
    ce_class_id_list = []
    for ceclass in ce_class_to_id_map:
        ce_class_id_list.append( ce_class_to_id_map[ceclass] )
    station_usage_results_json_list = [
        dict({ 
            "CE_class_ids": ce_class_id_list,
            "SE_type_weights": []
        })
    ]
    n_AC_chargers = 0
    n_DC_chargers = 0
    for evsetype in evsetypes_to_level_map:
        level = evsetypes_to_level_map[evsetype]
        if( level == "L1" or level == "L2" ):
            n_AC_chargers += 1
        else:
            n_DC_chargers += 1
    base_unit = 1.0 / (n_DC_chargers*2 + n_AC_chargers)
    for evsetype in evsetypes_to_level_map:
        level = evsetypes_to_level_map[evsetype]
        if( level == "L1" or level == "L2" ):
            station_usage_results_json_list[0]["SE_type_weights"].append( dict({
                    "SE_type": evsetype,
                    "weight": base_unit
                })
            )
        else:
            station_usage_results_json_list[0]["SE_type_weights"].append( dict({
                    "SE_type": evsetype,
                    "weight": 2*base_unit
                })
            )
    station_usage_results_file = os.path.join( write_to_dir, "station_usage_results.json")
    with open( station_usage_results_file, 'w') as f:
        json.dump(station_usage_results_json_list, f, indent=4)







######
######
######
######
######
######
#  CE_class/<ce_class_name>/CE_class_inputs.json
#  CE_class/<ce_class_name>/energy_vs_time.csv
def create_CE_class_inputs_json_files( cdm_inputs_dir,
                                       ce_class_names_list,
                                       ce_class_to_id_map,
                                       ce_class_to_evtype_map,
                                       evtype_to_batterysizekWh_map,
                                       evtype_to_whpermile_map,
                                       evsetypes_to_level_map ):
    ce_class_dir = os.path.join( cdm_inputs_dir, "CE_class" )
    for ce_class_name in ce_class_names_list:
        sub_ce_class_dir = os.path.join( ce_class_dir, ce_class_name )
        ## energy_vs_time.csv (Not used with agent-itineraries, so just put in bogus numbers)
        with open( os.path.join( sub_ce_class_dir, "energy_vs_time.csv" ), "w") as f:    
            f.write("time_step_sec,86400,1-day in seconds" + "\n")
            f.write("curve,," + "\n")
            f.write("10000.00,," + "\n")
            f.write("10000.00,," + "\n")
            f.write("10000.00,," + "\n")
            f.write("10000.00,," + "\n")
            f.write("10000.00,," + "\n")
            f.write("10000.00,," + "\n")
            f.write("10000.00,," + "\n")
        ## CE_class_inputs.json
        CE_class_inputs_json_dict = dict()
        CE_class_inputs_json_dict["CE_class_id"] = ce_class_to_id_map[ce_class_name]
        CE_class_inputs_json_dict["CE_class_type"] = "PUBLIC" 
        pev_type = ce_class_to_evtype_map[ce_class_name]
        CE_class_inputs_json_dict["PEV_type"] = pev_type
        CE_class_inputs_json_dict["pev_battery_kWh"] = evtype_to_batterysizekWh_map[pev_type]
        CE_class_inputs_json_dict["watt_hour_per_mile"] = evtype_to_whpermile_map[pev_type]
        CE_class_inputs_json_dict["num_bids_to_consider_for_scheduling"] = 1000
        CE_class_inputs_json_dict["CBM_model"] = "general_CBM"
        CE_class_inputs_json_dict["station_usage_model"] = "LD_HPC"
        CE_class_inputs_json_dict["SE_types_to_charge_at"] = []
        for evse_type in evsetypes_to_level_map:
            level = evsetypes_to_level_map[evse_type]
            if( level == "L1" ):
                min_net_charge_kWh = 1
            elif( level == "L2" ):
                min_net_charge_kWh = 5
            else:
                min_net_charge_kWh = 10
            CE_class_inputs_json_dict["SE_types_to_charge_at"].append(
                dict({
                    "SE_type": evse_type,
                    "min_net_charge_kWh": min_net_charge_kWh,
                    "step_3b_partial_charge_threashold": 0.9
                })
            )
        CE_class_inputs_json_dict["average_energy_per_charge_kWh"] = 50.0
        CE_class_inputs_json_dict["fraction_of_fleet"] = 1.0
        with open( os.path.join( sub_ce_class_dir, "CE_class_inputs.json" ), 'w') as json_file:
            json.dump(CE_class_inputs_json_dict, json_file, indent=4)














######
######
######
######
######
######
def create_CE_class_folders( cdm_inputs_dir ):
    
    ## Read in inputs/combined_itineraries/itinerary_move_events_v2.csv
    ##  and then determine the different EV_types that are in there.
    ##  Then, each EV_type becomes its own CE_class.
    ##  Then, we create the appropriate CE_classes folders.
    
    primary_MoveEv_df = pd.read_csv(
        os.path.join( cdm_inputs_dir, "combined_itineraries", "itinerary_move_events_v2.csv" ),
        header=0,             # row number to use as column names
        index_col = False,    # column to use as index
        sep=",",             # delimiter ("," is default)
        keep_default_na = False
    )
    # Grouping the lines of move events by their EV_type.
    grouped = primary_MoveEv_df.groupby("PEV_type")
    ev_type_names_list = list(set(grouped.groups.keys()))
    ce_class_names_list = ev_type_names_list.copy()  ## <--- for now I'm making them the same but that could change.
    ce_class_to_evtype_map = dict()
    for ii,ce_class_name in enumerate(ce_class_names_list):
        ce_class_to_evtype_map[ce_class_name] = ev_type_names_list[ii]
    ce_class_to_id_map = dict()
    for ii,ce_class_name in enumerate(ce_class_names_list):
        ce_class_to_id_map[ce_class_name] = ii+1
    
    # Creating a different dataframe for each group (or CE_class)
    sub_MoveEv_dfs = {name: group for name, group in grouped}
    for ceclassname,sub_df in sub_MoveEv_dfs.items():
        out_dir = os.path.join( cdm_inputs_dir, "itineraries", ceclassname )
        os.makedirs(out_dir, exist_ok=True)
        out_file_full_path = os.path.join( out_dir, "itinerary_move_events_v2.csv" )
        sub_df.to_csv( out_file_full_path, index=False )
    
    primary_initialSOC_df = pd.read_csv(
        os.path.join( cdm_inputs_dir, "combined_itineraries", "itinerary_initial_socs_v2.csv" ),
        header=0,             # row number to use as column names
        index_col = False,    # column to use as index
        sep=",",             # delimiter ("," is default)
        keep_default_na = False
    )
    sub_initialSOC_dfs = dict()
    for ceclassname,sub_df in sub_MoveEv_dfs.items():
        itinerary_names = sub_df["itinerary_name"]
        sub_initialSOC_dfs[ceclassname] = primary_initialSOC_df[
            primary_initialSOC_df["itinerary_name"].isin(itinerary_names)
        ]
    for ceclassname,sub_df in sub_initialSOC_dfs.items():
        out_dir = os.path.join( cdm_inputs_dir, "itineraries", ceclassname )
        os.makedirs(out_dir, exist_ok=True)
        out_file_full_path = os.path.join( out_dir, "itinerary_initial_socs_v2.csv" )
        sub_df.to_csv( out_file_full_path, index=False )
    
    primary_finalSOC_df = pd.read_csv(
        os.path.join( cdm_inputs_dir, "combined_itineraries", "itinerary_target_final_socs_v2.csv" ),
        header=0,             # row number to use as column names
        index_col = False,    # column to use as index
        sep=",",             # delimiter ("," is default)
        keep_default_na = False
    )
    sub_finalSOC_dfs = dict()
    for ceclassname,sub_df in sub_MoveEv_dfs.items():
        itinerary_names = sub_df["itinerary_name"]
        sub_finalSOC_dfs[ceclassname] = primary_finalSOC_df[
            primary_finalSOC_df["itinerary_name"].isin(itinerary_names)
        ]
    for ceclassname,sub_df in sub_finalSOC_dfs.items():
        out_dir = os.path.join( cdm_inputs_dir, "itineraries", ceclassname )
        os.makedirs(out_dir, exist_ok=True)
        out_file_full_path = os.path.join( out_dir, "itinerary_target_final_socs_v2.csv" )
        sub_df.to_csv( out_file_full_path, index=False )
    
    # Remove caches directory if it exists, so that any old cache files are cleared
    # in case the inputs are different now.
    caches_dir = os.path.join( cdm_inputs_dir, "itin_caches" )
    if os.path.exists(caches_dir):
        shutil.rmtree(caches_dir)
    
    # Finish making the CE_class directories in the other places they are needed.
    for ceclassname in ce_class_names_list:
        ##### os.makedirs(os.path.join( cdm_inputs_dir, "CBM", ceclassname ), exist_ok=True)
        os.makedirs(os.path.join( cdm_inputs_dir, "CE_class", ceclassname ), exist_ok=True)
        os.makedirs(os.path.join( cdm_inputs_dir, "itin_caches", ceclassname ), exist_ok=True)
    ## Make one more CBM folder that we will use unless we use a unique one.
    os.makedirs(os.path.join( cdm_inputs_dir, "CBM", "general_CBM" ), exist_ok=True)

    return ce_class_names_list, ce_class_to_id_map, ce_class_to_evtype_map





