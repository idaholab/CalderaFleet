# Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

## Assume the existence of user-friendly input files
## in 'path_to_user_friendly_inputs_dir' and 
## then save the real inputs in 'output_dir'

import pandas as pd
import os
import shutil
from datetime import datetime, timedelta
from app.ui_helpers import (
    file_copy_with_checks,
)
from pathlib import Path
import numpy

from app.ui_helpers import (
    arcDistanceOnEarthSphere,
    first_monday_morning_before
)

from app.validation import (
    validate_electric_vehicle_types_dataframe,
    validate_charger_types_dataframe,
    validate_fleet_vehicles_dataframe,
    validate_locations_dataframe,
    validate_trips_dataframe,
    validate_dwell_charging_dataframe,
    validate_midroute_charging_dataframe,
    validate_cdm_workbook_sheet_names,
    ELECTRIC_VEHICLE_TYPES_BASE_NAME,
    CHARGER_TYPES_BASE_NAME,
    FLEET_VEHICLES_BASE_NAME,
    LOCATIONS_BASE_NAME,
    STATION_LOCATIONS_BASE_NAME,
    TRIPS_BASE_NAME,
    DWELL_CHARGING_BASE_NAME,
    MIDROUTE_CHARGING_BASE_NAME,
    STATION_CONFIGURATION_BASE_NAME,
    DWELL_EVENTS_BASE_NAME,
    REQUIRED_CHARGER_TYPES_COLUMNS,
    REQUIRED_MIDROUTE_CHARGING_COLUMNS,
    REQUIRED_DWELL_CHARGING_COLUMNS
)

# output_dir = "aitin_inputs"
# path_to_user_friendly_inputs_dir = "uf_inputs"
# path_to_default_charging_models = "default_charging_models"


##
## Convert the vehicle_types sheet dataframe to an EV_inputs dataframe.
##
def convert_electric_vehicle_types_to_ev_inputs_dataframe( vtdf, write_to_disk_bool=False, write_to_disk_full_filepath="" ):
    evinputs_col_titles = [
        "EV_type",
        "battery_chemistry",
        "usable_battery_size_kWh",
        "range_miles",
        "efficiency_Wh/Mile",
        "AC_charge_rate_kW",
        "DCFC_capable",
        "max_c_rate",
        "pack_voltage_at_peak_power_V"
    ]
    evinputs_data = dict()
    for coltitle in evinputs_col_titles:
        evinputs_data[coltitle] = []
    for i in range(0,len(vtdf)):
        row = vtdf.iloc[[i]]
        EV_type = row["vehicle_type"].item()
        battery_size_kWh = row["battery_size_kWh"].item()
        efficiency_miles_per_kWh = row["efficiency_miles_per_kWh"].item()
        evinputs_data["EV_type"].append( EV_type )
        evinputs_data["battery_chemistry"].append( "NMC" )
        evinputs_data["usable_battery_size_kWh"].append( battery_size_kWh )
        evinputs_data["range_miles"].append( (battery_size_kWh * efficiency_miles_per_kWh) )
        evinputs_data["efficiency_Wh/Mile"].append( (1000.0 / efficiency_miles_per_kWh) )
        evinputs_data["AC_charge_rate_kW"].append( 19.2 )
        evinputs_data["DCFC_capable"].append( "TRUE" )
        evinputs_data["max_c_rate"].append( 3.3 )
        evinputs_data["pack_voltage_at_peak_power_V"].append( 900 )
    # Create the dataframe.
    evinputs_df = pd.DataFrame.from_dict(evinputs_data) 
    evinputs_df = evinputs_df.reindex(columns=evinputs_col_titles)
    # Writing a dataframe to CSV
    if( write_to_disk_bool and write_to_disk_full_filepath != "" ):
        evinputs_df.to_csv(
            write_to_disk_full_filepath,
            index=False
        )
    return evinputs_df


##
## Convert the charger_types sheet dataframe to an EVSE_inputs dataframe.
##
def convert_charger_types_to_EVSE_inputs_dataframe( ctdf, write_to_disk_bool=False, write_to_disk_full_filepath="" ):
    evseinputs_col_titles = [
        "EVSE_type",
        "EVSE_level",
        "EVSE_phase_connection",
        "AC/DC_power_limit_kW",
        "AC/DC_voltage_limits_V",
        "AC/DC_current_limit_A",
        "standby_real_power_kW",
        "standby_reactive_power_kVAR"
    ]
    evseinputs_data = dict()
    for coltitle in evseinputs_col_titles:
        evseinputs_data[coltitle] = []
    for i in range(0,len(ctdf)):
        row = ctdf.iloc[[i]]
        EVSE_type = row["charger_type"].item()
        EVSE_level = row["charger_level"].item()
        EVSE_phase_connection = row["charger_phase_connection"].item()
        evseinputs_data["EVSE_type"].append( EVSE_type )
        evseinputs_data["EVSE_level"].append( EVSE_level )
        evseinputs_data["EVSE_phase_connection"].append( EVSE_phase_connection )
        evseinputs_data["AC/DC_power_limit_kW"].append( row["AC/DC_power_limit_kW"].item() )
        evseinputs_data["AC/DC_voltage_limits_V"].append( row["AC/DC_voltage_limits_V"].item() )
        evseinputs_data["AC/DC_current_limit_A"].append( row["AC/DC_current_limit_A"].item() )
        evseinputs_data["standby_real_power_kW"].append( row["standby_real_power_kW"].item() )
        evseinputs_data["standby_reactive_power_kVAR"].append( row["standby_reactive_power_kVAR"].item() )
    # Create the dataframe.
    evseinputs_df = pd.DataFrame.from_dict(evseinputs_data) 
    evseinputs_df = evseinputs_df.reindex(columns=evseinputs_col_titles)
    # Writing a dataframe to CSV
    if( write_to_disk_bool and write_to_disk_full_filepath != "" ):
        evseinputs_df.to_csv(
            write_to_disk_full_filepath,
            index=False
        )
    return evseinputs_df

##
## Convert the EVSE_inputs dataframe to a charger_types dataframe.
##
def convert_EVSE_inputs_to_charger_types_dataframe( evse_inputs_df, write_to_disk_bool=False, write_to_disk_full_filepath="" ):
    charger_types_col_titles = REQUIRED_CHARGER_TYPES_COLUMNS
    charger_types_data = dict()
    for coltitle in charger_types_col_titles:
        charger_types_data[coltitle] = []
    for i in range(0,len(evse_inputs_df)):
        row = evse_inputs_df.iloc[[i]]
        charger_type = row["EVSE_type"].item()
        charger_level = row["EVSE_level"].item()
        charger_phase_connection = row["EVSE_phase_connection"].item()
        charger_types_data["charger_type"].append( charger_type )
        charger_types_data["charger_level"].append( charger_level )
        charger_types_data["charger_phase_connection"].append( charger_phase_connection )
        charger_types_data["AC/DC_power_limit_kW"].append( row["AC/DC_power_limit_kW"].item() )
        charger_types_data["AC/DC_voltage_limits_V"].append( row["AC/DC_voltage_limits_V"].item() )
        charger_types_data["AC/DC_current_limit_A"].append( row["AC/DC_current_limit_A"].item() )
        charger_types_data["standby_real_power_kW"].append( row["standby_real_power_kW"].item() )
        charger_types_data["standby_reactive_power_kVAR"].append( row["standby_reactive_power_kVAR"].item() )
    # Create the dataframe.
    charger_type_df = pd.DataFrame.from_dict(charger_types_data) 
    charger_type_df = charger_type_df.reindex(columns=charger_types_col_titles)
    # Writing a dataframe to CSV
    if( write_to_disk_bool and write_to_disk_full_filepath != "" ):
        charger_type_df.to_csv(
            write_to_disk_full_filepath,
            index=False
        )
    return charger_type_df


def process_user_friendly_routes_analysis_inputs_from_pandas_dataframes(
                                                          output_dir,
                                                          path_to_default_charging_models,
                                                          vehicles_df,
                                                          trips_df,
                                                          vehicle_types_df,
                                                          locations_df,
                                                          dwell_charging_df,
                                                          midroute_charging_df = None,
                                                          charger_types_df = None ):

    ##### Output the following files:
    #  
    #   EV_inputs.csv
    #   EVSE_inputs.csv
    #   station.csv
    #   private_stations.csv
    #   SE.csv
    #   itinerary_move_events_v2.csv
    #   itinerary_initial_socs_v2.csv
    #   itinerary_target_final_socs_v2.csv
    #

    ##### Example of a move events file
    # PEV_type,itinerary_name,leg_start_time_sec,leg_end_time_sec,destination_type,EVSE_available_at_destination,start_long,start_lat,end_long,end_lat
    # bev300_300kW,12,43546.57056,44416.15056,DwellType::Destination,_PRIVATE_{1032;1035},-76.80297360599997,37.38219592600007,-76.68500039599996,37.28608132400007
    # bev300_300kW,12,47579.122800000005,48269.18580000001,DwellType::Destination,_PRIVATE_{1011;1017;1010},-76.68500039599996,37.28608132400007,-76.75735431699997,37.266313927000056
    # ....
    # bev300_300kW,12,330087.16728,330663.82128,DwellType::Destination,None,-77.37577957199994,37.35144317200008,-77.37430999699995,37.31920583800007


    ###### Creating a dataframe from a dictionary
    # data = {"col_1": [33, 22, 11, 100], "col_2": ["aa", "bb", "cc", "dd"]}
    # df = pd.DataFrame.from_dict(data)
    # # Setting the order of the columns
    # col_titles = ["col_1", "col_2"]
    # df = df.reindex(columns=col_titles)
    # # Writing a dataframe to CSV
    # df.to_csv("the_file.csv", index=False)


    ####################
    ## Initial things ##
    ####################

    station_id_counter = 1
    SE_id_counter = 1
    all_location_ids_list = locations_df["location_id"].to_list()
    if( len( set(all_location_ids_list) ) != len(all_location_ids_list) ):
        print("ERROR: There are probably repeat location_ids")
    location_id_to_num_ports_map = dwell_charging_df.set_index("location_id")["number_of_ports"].to_dict()
    for locid in all_location_ids_list:
        if( locid not in location_id_to_num_ports_map ):
            location_id_to_num_ports_map[locid] = 0
    location_id_to_latitude_map = locations_df.set_index("location_id")["latitude"].to_dict()
    location_id_to_longitude_map = locations_df.set_index("location_id")["longitude"].to_dict()
    location_id_to_short_description = locations_df.set_index("location_id")["short_description"].to_dict()
    location_id_to_long_description = locations_df.set_index("location_id")["long_description"].to_dict()
    all_vehicle_ids_list = vehicles_df["vehicle_id"].to_list()
    vehicle_id_to_EV_type_map = vehicles_df.set_index("vehicle_id")["vehicle_type"].to_dict()
    vehicle_id_to_startSOCPercent_map = vehicles_df.set_index("vehicle_id")["start_SOC_percent"].to_dict()
    if "target_end_SOC_percent" in vehicles_df.columns:
        vehicle_id_to_endSOCPercent_map = vehicles_df.set_index("vehicle_id")["target_end_SOC_percent"].to_dict()
    else:
        vehicle_id_to_endSOCPercent_map = dict()
        for vid in all_vehicle_ids_list:
            vehicle_id_to_endSOCPercent_map[vid] = 20.0

    # To be finished later.
    station_id_to_location_id_map = dict()
    location_id_to_station_id_map = dict()
    for locid in all_location_ids_list:
        location_id_to_station_id_map[locid] = None



    #####################
    ## EVSE_inputs.csv ##
    #####################
    if( charger_types_df is not None ):
        convert_charger_types_to_EVSE_inputs_dataframe( charger_types_df,
                                                        write_to_disk_bool = True,
                                                        write_to_disk_full_filepath = os.path.join( output_dir, "EVSE_inputs.csv" ) )
    else:
        path_to_default_EVSE_inputs = os.path.join( path_to_default_charging_models, "EVSE_inputs.csv" )
        shutil.copy(
            path_to_default_EVSE_inputs,
            os.path.join( output_dir, "EVSE_inputs.csv" )
        )




    ###################
    ## EV_inputs.csv ##
    ###################
    
    # Convert the 'vehicle_types_df' to a 'EV_inputs' dataframe and write it to a 'EV_inputs.csv' file.
    convert_electric_vehicle_types_to_ev_inputs_dataframe( vehicle_types_df,
                                                           write_to_disk_bool = True,
                                                           write_to_disk_full_filepath = os.path.join( output_dir, "EV_inputs.csv" ) )




    #################
    ## station.csv ##
    #################
    # station_id,
    # lat,
    # long
    ##########################
    ## private_stations.csv ##
    ##########################
    # station_id
    ############
    ## SE.csv ##
    ############
    # SE_id
    # SE_type
    # station_id
    station_col_titles = [
        "station_id",
        "lat",
        "long"
    ]
    station_data = dict()
    for coltitle in station_col_titles:
        station_data[coltitle] = []
    private_station_col_titles = [
        "station_id",
        "maximize_plugin_time"
    ]
    private_station_data = dict()
    for coltitle in private_station_col_titles:
        private_station_data[coltitle] = []

    SE_csv_file_col_titles = [
        "SE_id",
        "SE_type",
        "station_id"
    ]
    SE_csv_file_data = dict()
    for coltitle in SE_csv_file_col_titles:
        SE_csv_file_data[coltitle] = []
    
    # Used for disambiguating public and private stations at the same location.
    private_destination_station_ids_set = set()
    station_id_to_other_station_id_at_almost_same_location_if_needed = dict()
    
    ###############################################################
    ## First, loop over the rows in the dwell charging dataframe ##
    ###############################################################
    for i in range(0,len(dwell_charging_df)):
        row = dwell_charging_df.iloc[[i]]
        number_of_ports = row["number_of_ports"].item()
        # Only create the station if there are more than zero ports.
        if( number_of_ports > 0 ):
            EVSE_type = row["charger_type"].item()
            location_id = row["location_id"].item()
            if( location_id in location_id_to_station_id_map and location_id_to_station_id_map[location_id] != None ):
                station_id = location_id_to_station_id_map[location_id]
            else:
                station_id = station_id_counter
                station_id_counter += 1
                
                station_id_to_location_id_map[station_id] = (location_id,"dwell")
                location_id_to_station_id_map[location_id] = station_id
                station_data["station_id"].append( station_id )
                station_data["lat"].append( location_id_to_latitude_map[location_id] )
                station_data["long"].append( location_id_to_longitude_map[location_id] )
                
                private_station_data["station_id"].append( station_id )
                private_station_data["maximize_plugin_time"].append( "true" )   ## <---- For destination/dwell locations we always turn on
                                                                                ##       the 'maximize-plugin-time' option.
                                                                                ##       (maximizing the time plugged-in during the dwell
                                                                                ##        period so that SCM strategies can be employed)

            # Make sure this station_id is marked as private
            # so we can know that later in this algorithm.
            private_destination_station_ids_set.add( station_id )
            
            ## Append the ports at this station. (if the station
            ##   already existed, then we are adding more ports).
            for jj in range(0,number_of_ports):
                se_id = SE_id_counter
                SE_csv_file_data["SE_id"].append( se_id )
                SE_csv_file_data["SE_type"].append( EVSE_type )
                SE_csv_file_data["station_id"].append( station_id )
                SE_id_counter += 1

    ##########################################################################
    ## Second, loop over the rows in the PUBLIC midroute charging dataframe ##
    ##########################################################################
    if( midroute_charging_df is not None ):
        for i in range(0,len(midroute_charging_df)):
            row = midroute_charging_df.iloc[[i]]
            number_of_ports = int(row["number_of_ports"].item())
            # Only create the station if there are more than zero ports.
            if( number_of_ports > 0 ):
                EVSE_type = row["charger_type"].item()
                location_id = row["location_id"].item()
                if( location_id in location_id_to_station_id_map and location_id_to_station_id_map[location_id] != None ):
                    pre_existing_station_id = location_id_to_station_id_map[location_id]
                    if( pre_existing_station_id in private_destination_station_ids_set ):
                        # The pre-existing station id at this location is already a private station so we
                        # need to create a new station_id at a slightly-perturbed lon,lat. 
                        if( pre_existing_station_id in station_id_to_other_station_id_at_almost_same_location_if_needed ):
                            station_id = station_id_to_other_station_id_at_almost_same_location_if_needed[ pre_existing_station_id ]
                        else:
                            ## Make a new station_id that is at the same location (because this one is private and not public)
                            ## and we need to slightly perturb the lon,lat so it's a different location down in CDM.
                            station_id = station_id_counter
                            station_id_counter += 1
                            station_id_to_other_station_id_at_almost_same_location_if_needed[ pre_existing_station_id ] = station_id
                            station_data["station_id"].append( station_id )
                            station_id_to_location_id_map[station_id] = (location_id,"midroute")
                            
                            purturb_lonlat_amount = 0.000412  ## About 150 feet in longitude-direction-distance.
                            station_data["lat"].append( location_id_to_latitude_map[location_id] + purturb_lonlat_amount )
                            station_data["long"].append( location_id_to_longitude_map[location_id] + purturb_lonlat_amount )
                    
                    else:
                        # It's already a public station so we can use it.
                        station_id = pre_existing_station_id
                else:
                    ## Create completely new station id.
                    station_id = station_id_counter
                    station_id_counter += 1
                    
                    station_id_to_location_id_map[station_id] = (location_id,"midroute")
                    location_id_to_station_id_map[location_id] = station_id
                    station_data["station_id"].append( station_id )
                    station_data["lat"].append( location_id_to_latitude_map[location_id] )
                    station_data["long"].append( location_id_to_longitude_map[location_id] )
                    
                    ## NOTE: This isn't a private station so we don't add it to 'private_station_data'.
                    
                ## Append the ports at this station. (if the station
                ##   already existed, then we are adding more ports).
                for jj in range(0,number_of_ports):
                    se_id = SE_id_counter
                    SE_csv_file_data["SE_id"].append( se_id )
                    SE_csv_file_data["SE_type"].append( EVSE_type )
                    SE_csv_file_data["station_id"].append( station_id )
                    SE_id_counter += 1

    # If there are no stations, then add one in the middle of the Atlantic Ocean.
    # (there should always be at least one station for CDM to run)
    if( len(station_data["station_id"]) == 0 ):
        station_id = station_id_counter
        station_data["station_id"].append(station_id)
        station_data["lat"].append(0.00)
        station_data["long"].append(0.00)
        private_station_data["station_id"].append( station_id )
        private_station_data["maximize_plugin_time"].append( "false" )
        station_id_counter += 1
        se_id = SE_id_counter
        SE_csv_file_data["SE_id"].append( se_id )
        SE_csv_file_data["SE_type"].append( "L2_7200W" )
        SE_csv_file_data["station_id"].append( station_id )
        SE_id_counter += 1
    
    # Create the dataframe.
    station_df = pd.DataFrame.from_dict(station_data) 
    station_df = station_df.reindex(columns=station_col_titles)
    # Create the dataframe.
    private_station_df = pd.DataFrame.from_dict(private_station_data) 
    # Create the dataframe.
    SE_csv_file_df = pd.DataFrame.from_dict(SE_csv_file_data) 
    SE_csv_file_df = SE_csv_file_df.reindex(columns=SE_csv_file_col_titles)
    # Writing a dataframes to CSV
    station_df.to_csv(
        os.path.join( output_dir, "station.csv" ),
        index=False
    )
    private_station_df.to_csv(
        os.path.join( output_dir, "private_stations.csv" ),
        index=False
    )
    SE_csv_file_df.to_csv(
        os.path.join( output_dir, "SE.csv" ),
        index=False
    )




    ##################################
    ## itinerary_move_events_v2.csv ##
    ##################################
    # PEV_type,
    # itinerary_name,
    # leg_start_time_sec,
    # leg_end_time_sec,
    # destination_type,
    # EVSE_available_at_destination,
    # start_long,
    # start_lat,
    # end_long,
    # end_lat
    ###################################
    ## itinerary_initial_socs_v2.csv ##
    ###################################
    # itinerary_name,
    # start_soc
    ########################################
    ## itinerary_target_final_socs_v2.csv ##
    ########################################
    # itinerary_name,
    # end_soc
    move_events_col_titles = [
        "PEV_type",
        "itinerary_name",
        "leg_start_time_sec",
        "leg_end_time_sec",
        "destination_type",
        "EVSE_available_at_destination",
        "start_long",
        "start_lat",
        "end_long",
        "end_lat"
    ]
    move_events_data = dict()
    for coltitle in move_events_col_titles:
        move_events_data[coltitle] = []
    initial_socs_col_titles = [
        "itinerary_name",
        "start_soc"
    ]
    initial_socs_data = dict()
    for coltitle in initial_socs_col_titles:
        initial_socs_data[coltitle] = []
    target_final_socs_col_titles = [
        "itinerary_name",
        "end_soc"
    ]
    target_final_socs_data = dict()
    for coltitle in target_final_socs_col_titles:
        target_final_socs_data[coltitle] = []

    earliest_datetime = datetime(9999, 1, 1)
    for i in range(0,len(trips_df)):
        row = trips_df.iloc[[i]]
        departure_time = pd.to_datetime(row["departure_time"].item())
        arrival_time = pd.to_datetime(row["arrival_time"].item()) 
        if( departure_time < earliest_datetime ):
            earliest_datetime = departure_time
        if( arrival_time < earliest_datetime ):
            earliest_datetime = arrival_time

    first_monday_morning_before_earliest_datetime = first_monday_morning_before( earliest_datetime )

    for i in range(0,len(trips_df)):
        row = trips_df.iloc[[i]]
        vehicle_id = row["vehicle_id"].item()
        departure_location_id = row["departure_location_id"].item()
        departure_time = pd.to_datetime(row["departure_time"].item())
        
        arrival_location_id = row["arrival_location_id"].item()
        arrival_time = pd.to_datetime(row["arrival_time"].item()) 
        
        departure_time_sec = int((departure_time - first_monday_morning_before_earliest_datetime).total_seconds())
        arrival_time_sec = int((departure_time - first_monday_morning_before_earliest_datetime).total_seconds())

        if( location_id_to_station_id_map[arrival_location_id] != None ):
            # We make sure to add both the public and private station near the arrival location.
            arrival_station_id = location_id_to_station_id_map[arrival_location_id]
            evse_at_dest = "_PRIVATE_{"+str(arrival_station_id)
            if( arrival_station_id in station_id_to_other_station_id_at_almost_same_location_if_needed ):
                other_close_station_id = station_id_to_other_station_id_at_almost_same_location_if_needed[ arrival_station_id ]
                evse_at_dest += (";"+str(other_close_station_id))  ## <-- note it's a semi-colon not a comma.
            evse_at_dest += "}"
        else:
            evse_at_dest = "None"
        
        move_events_data["PEV_type"].append( vehicle_id_to_EV_type_map[vehicle_id] )
        move_events_data["itinerary_name"].append( vehicle_id )
        move_events_data["leg_start_time_sec"].append( departure_time_sec )
        move_events_data["leg_end_time_sec"].append( arrival_time_sec )
        move_events_data["destination_type"].append("DwellType::Destination1")
        move_events_data["EVSE_available_at_destination"].append( evse_at_dest )
        move_events_data["start_long"].append( location_id_to_longitude_map[departure_location_id] )
        move_events_data["start_lat"].append( location_id_to_latitude_map[departure_location_id] )
        move_events_data["end_long"].append( location_id_to_longitude_map[arrival_location_id] )
        move_events_data["end_lat"].append( location_id_to_latitude_map[arrival_location_id] )

    for vhid in all_vehicle_ids_list:
        initial_socs_data["itinerary_name"].append( vhid )
        initial_socs_data["start_soc"].append( 0.01*vehicle_id_to_startSOCPercent_map[vhid] )
        target_final_socs_data["itinerary_name"].append( vhid )
        target_final_socs_data["end_soc"].append( 0.01*vehicle_id_to_endSOCPercent_map[vhid] )

    # Create the dataframe.
    move_events_df = pd.DataFrame.from_dict(move_events_data) 
    move_events_df = move_events_df.reindex(columns=move_events_col_titles)
    # Create the dataframe.
    initial_socs_df = pd.DataFrame.from_dict(initial_socs_data) 
    initial_socs_df = initial_socs_df.reindex(columns=initial_socs_col_titles)
    # Create the dataframe.
    target_final_socs_df = pd.DataFrame.from_dict(target_final_socs_data) 
    target_final_socs_df = target_final_socs_df.reindex(columns=target_final_socs_col_titles)
    # Writing a dataframes to CSV
    move_events_df.to_csv(
        os.path.join( output_dir, "itinerary_move_events_v2.csv" ),
        index=False
    )
    initial_socs_df.to_csv(
        os.path.join( output_dir, "itinerary_initial_socs_v2.csv" ),
        index=False
    )
    target_final_socs_df.to_csv(
        os.path.join( output_dir, "itinerary_target_final_socs_v2.csv" ),
        index=False
    )

    return station_id_to_location_id_map, first_monday_morning_before_earliest_datetime


def process_user_friendly_routes_analysis_inputs_from_df_dataframes_dict( output_dir,
                                                                          path_to_default_charging_models,
                                                                          dict_with_uf_dataframes ):
    vehicles_df = dict_with_uf_dataframes[FLEET_VEHICLES_BASE_NAME]
    trips_df = dict_with_uf_dataframes[TRIPS_BASE_NAME]
    vehicle_types_df = dict_with_uf_dataframes[ELECTRIC_VEHICLE_TYPES_BASE_NAME]
    print("vehicle_types_df: \n",vehicle_types_df)
    locations_df = dict_with_uf_dataframes[LOCATIONS_BASE_NAME]
    dwell_charging_df = dict_with_uf_dataframes[DWELL_CHARGING_BASE_NAME]
    midroute_charging_df = dict_with_uf_dataframes[MIDROUTE_CHARGING_BASE_NAME]
    if( CHARGER_TYPES_BASE_NAME in dict_with_uf_dataframes and dict_with_uf_dataframes[CHARGER_TYPES_BASE_NAME] is not None ):
        charger_types_df = dict_with_uf_dataframes[CHARGER_TYPES_BASE_NAME]
    else:
        evse_inputs_df = pd.read_csv( os.path.join( path_to_default_charging_models, "EVSE_inputs.csv" ), keep_default_na = False, index_col = False )
        charger_types_df = convert_EVSE_inputs_to_charger_types_dataframe( evse_inputs_df )
    station_id_to_location_id_map, first_monday_morning_before_earliest_datetime = \
                            process_user_friendly_routes_analysis_inputs_from_pandas_dataframes(
                                                                        output_dir,
                                                                        path_to_default_charging_models,
                                                                        vehicles_df,
                                                                        trips_df,
                                                                        vehicle_types_df,
                                                                        locations_df,
                                                                        dwell_charging_df,
                                                                        midroute_charging_df,
                                                                        charger_types_df )
    return station_id_to_location_id_map, first_monday_morning_before_earliest_datetime


def process_user_friendly_routes_analysis_inputs_from_excel_file_with_sheets( output_dir,
                                                                              path_to_default_charging_models,
                                                                              path_to_input_xlsx_with_sheets ):

    optional_sheets_not_included_by_user_list = []
    
    # Pass sheet_name=None to get a dict of {sheet_name: dataframe}
    sheets = pd.read_excel(path_to_input_xlsx_with_sheets, sheet_name=None, engine="openpyxl")
    sheets_names_list = list(sheets.keys())
    validate_cdm_workbook_sheet_names( sheets_names_list )
    
    vehicle_types_df = sheets[ELECTRIC_VEHICLE_TYPES_BASE_NAME]
    if( CHARGER_TYPES_BASE_NAME in sheets and sheets[CHARGER_TYPES_BASE_NAME] is not None ):
        charger_types_df = sheets[CHARGER_TYPES_BASE_NAME]
    else:
        evse_inputs_df = pd.read_csv( os.path.join( path_to_default_charging_models, "EVSE_inputs.csv" ), keep_default_na = False, index_col = False )
        charger_types_df = convert_EVSE_inputs_to_charger_types_dataframe( evse_inputs_df )
        optional_sheets_not_included_by_user_list.append(CHARGER_TYPES_BASE_NAME)
    vehicles_df = sheets[FLEET_VEHICLES_BASE_NAME]
    locations_df = sheets[LOCATIONS_BASE_NAME]
    trips_df = sheets[TRIPS_BASE_NAME]
    if( DWELL_CHARGING_BASE_NAME in sheets ):
        dwell_charging_df = sheets[DWELL_CHARGING_BASE_NAME]
    else:
        ## Make an empty dataframe with the required columns
        dwell_charging_df = pd.DataFrame(columns=REQUIRED_DWELL_CHARGING_COLUMNS)
        optional_sheets_not_included_by_user_list.append(DWELL_CHARGING_BASE_NAME)
    if( MIDROUTE_CHARGING_BASE_NAME in sheets ):
        midroute_charging_df = sheets[MIDROUTE_CHARGING_BASE_NAME]
    else:
        ## Make an empty dataframe with the required columns
        midroute_charging_df = pd.DataFrame(columns=REQUIRED_MIDROUTE_CHARGING_COLUMNS)
        optional_sheets_not_included_by_user_list.append(MIDROUTE_CHARGING_BASE_NAME)
    
    # Validate dataframes
    validate_electric_vehicle_types_dataframe( vehicle_types_df, ELECTRIC_VEHICLE_TYPES_BASE_NAME+".csv" )
    validate_charger_types_dataframe( charger_types_df, CHARGER_TYPES_BASE_NAME+".csv" )
    validate_fleet_vehicles_dataframe( vehicles_df, FLEET_VEHICLES_BASE_NAME+".csv" )
    validated_locations_df = validate_locations_dataframe( locations_df, LOCATIONS_BASE_NAME+".csv" )
    valid_location_ids_set = set(validated_locations_df["location_id"].to_list())
    validate_trips_dataframe( trips_df, valid_location_ids_set, TRIPS_BASE_NAME+".csv" )
    allowed_charger_types = charger_types_df["charger_type"].to_list()
    validate_dwell_charging_dataframe( dwell_charging_df, DWELL_CHARGING_BASE_NAME+".csv", allowed_charger_types )
    validate_midroute_charging_dataframe( midroute_charging_df, MIDROUTE_CHARGING_BASE_NAME+".csv", allowed_charger_types )

    dict_with_uf_dataframes = dict({
        FLEET_VEHICLES_BASE_NAME: vehicles_df,
        TRIPS_BASE_NAME: trips_df,
        ELECTRIC_VEHICLE_TYPES_BASE_NAME: vehicle_types_df,
        LOCATIONS_BASE_NAME: locations_df,
        DWELL_CHARGING_BASE_NAME: dwell_charging_df,
        MIDROUTE_CHARGING_BASE_NAME: midroute_charging_df,
        CHARGER_TYPES_BASE_NAME: charger_types_df
    })
    # Returns the original user-friendly dataframes.
    station_id_to_location_id_map, first_monday_morning_before_earliest_datetime = \
                            process_user_friendly_routes_analysis_inputs_from_df_dataframes_dict(
                                                        output_dir,
                                                        path_to_default_charging_models,
                                                        dict_with_uf_dataframes )
    
    # Return the uf dataframes, and a dictionary mapping station_id to location_id.
    return dict_with_uf_dataframes, station_id_to_location_id_map, first_monday_morning_before_earliest_datetime, optional_sheets_not_included_by_user_list









## After processing the user-friendly inputs files, all the Caldera_CDM-required files
## are saved into 'simplecsv_inputs_dir' (all in the same directory). Then, this function
## copies the files from 'simplecsv_inputs_dir' into their complex directory-structure
## in 'cdm_inputs_dir' to be actually used by Caldera_CDM as inputs.
def copy_inputs_files_into_cdm_inputs_dir_folder_structure( simplecsv_inputs_dir, cdm_inputs_dir ):
    
    Path( os.path.join( cdm_inputs_dir, "charging_models" ) ).mkdir(parents=True, exist_ok=True)
    Path( os.path.join( cdm_inputs_dir, "topology" ) ).mkdir(parents=True, exist_ok=True)
    Path( os.path.join( cdm_inputs_dir, "combined_itineraries" ) ).mkdir(parents=True, exist_ok=True)
    
    file_copy_with_checks(os.path.join( simplecsv_inputs_dir, "EV_inputs.csv" ),
                          os.path.join( cdm_inputs_dir, "charging_models", "EV_inputs.csv" ) )
    file_copy_with_checks(os.path.join( simplecsv_inputs_dir, "EVSE_inputs.csv" ),
                          os.path.join( cdm_inputs_dir, "charging_models", "EVSE_inputs.csv" ) )
    file_copy_with_checks(os.path.join( simplecsv_inputs_dir, "station.csv" ),
                          os.path.join( cdm_inputs_dir, "topology", "station.csv" ) )
    file_copy_with_checks(os.path.join( simplecsv_inputs_dir, "private_stations.csv" ),
                          os.path.join( cdm_inputs_dir, "topology", "private_stations.csv" ) )
    file_copy_with_checks(os.path.join( simplecsv_inputs_dir, "SE.csv" ),
                          os.path.join( cdm_inputs_dir, "topology", "SE.csv" ) )
    file_copy_with_checks(os.path.join( simplecsv_inputs_dir, "itinerary_move_events_v2.csv" ),
                          os.path.join( cdm_inputs_dir, "combined_itineraries", "itinerary_move_events_v2.csv" ) )
    file_copy_with_checks(os.path.join( simplecsv_inputs_dir, "itinerary_initial_socs_v2.csv" ),
                          os.path.join( cdm_inputs_dir, "combined_itineraries", "itinerary_initial_socs_v2.csv" ) )
    file_copy_with_checks(os.path.join( simplecsv_inputs_dir, "itinerary_target_final_socs_v2.csv" ),
                          os.path.join( cdm_inputs_dir, "combined_itineraries", "itinerary_target_final_socs_v2.csv" ) )







### Process and prepare the outputs of Caldera_CDM (routes analysis)
### for input into Caldera_ICM (power profile and costs analysis)
def process_CDM_outputs_to_prepare_for_ICM( dict_with_uf_dataframes,
                                            station_id_to_location_id_map,
                                            first_monday_morning_before_earliest_datetime,
                                            path_to_cdm_outputs,
                                            path_to_foricm_outputs ):

    CE_ICM_path = path_to_cdm_outputs / "CE_ICM.csv"
    SE_ICM_path = path_to_cdm_outputs / "SE_ICM.csv"
    
    #################################################################
    ## Load 'CE_ICM.csv' to convert to 'Dwell_Events.csv' ##
    #################################################################
    cedf = pd.read_csv(
        CE_ICM_path,
        header=0,             # row number to use as column names
        index_col = False,    # column to use as index
        sep=",",             # delimiter ("," is default)
        keep_default_na = False
    )
    ## Correct any initial or final soc values to account for small numerical issues.
    cedf.loc[cedf["soc_i"] < 0.00, "soc_i"] = 0.00
    cedf.loc[cedf["soc_i"] > 1.00, "soc_i"] = 1.00
    cedf.loc[cedf["soc_f"] < 0.00, "soc_f"] = 0.00
    cedf.loc[cedf["soc_f"] > 1.00, "soc_f"] = 1.00
    ## Old and new col names, and change the names.
    old_and_new_cols_names = dict({
        "charge_event_id": "dwell_event_id",
        "SE_id": "charger_id",
        "pev_id": "vehicle_id",
        "pev_type": "vehicle_type",
        "start_time": "dwell_start_time",
        "end_time_prk": "dwell_end_time",
        "soc_i": "arrival_SOC_percent",
        "soc_f": "departure_SOC_percent"
    })
    new_cols_order = [
        "dwell_event_id",
        "charger_id",
        "vehicle_id",
        "vehicle_type",
        "dwell_start_time",
        "dwell_end_time",
        "arrival_SOC_percent",
        "departure_SOC_percent"
    ]
    dwellevents_data = dict()
    for oldcolname, newcolname in old_and_new_cols_names.items():
        dwellevents_data[newcolname] = cedf[oldcolname].to_list()
    # Convert the time from hrs to a datetime.
    for i in range(0,len(cedf)):
        dwellevents_data["dwell_start_time"][i] = first_monday_morning_before_earliest_datetime + timedelta(hours=dwellevents_data["dwell_start_time"][i])
        dwellevents_data["dwell_end_time"][i] = first_monday_morning_before_earliest_datetime + timedelta(hours=dwellevents_data["dwell_end_time"][i])
    # Convert the SOC from ratio to percent.
    for i in range(0,len(cedf)):
        dwellevents_data["arrival_SOC_percent"][i] *= 100.0
        dwellevents_data["departure_SOC_percent"][i] *= 100.0
    dwellevents_df = pd.DataFrame.from_dict(dwellevents_data)
    dwellevents_df = dwellevents_df.reindex(columns=new_cols_order)    


    #################################################################
    ## Load 'SE_ICM.csv' to convert to 'Station_Configuration.csv' ##
    #################################################################
    sedf = pd.read_csv(
        SE_ICM_path,
        header=0,             # row number to use as column names
        index_col = False,    # column to use as index
        sep=",",             # delimiter ("," is default)
        keep_default_na = False
    )
    old_and_new_cols_names = dict({
        "SE_id": "charger_id",
        "SE_type": "charger_type",
        "node_id": "station_id"
    })
    keep_cols_sedf = list(old_and_new_cols_names.keys())
    sedf = sedf[keep_cols_sedf]
    sedf = sedf.rename(columns=old_and_new_cols_names)
    
    ################################################
    ###  Generate "Station_Locations" dataframe. ###
    ################################################
    
    sl_colnames = ["station_id","location_id","station_type"]
    sl_datadict = dict()
    for cn in sl_colnames:
        sl_datadict[cn] = []
    for station_id in station_id_to_location_id_map:
        (location_id,station_type) = station_id_to_location_id_map[station_id]
        sl_datadict["station_id"].append( station_id )
        sl_datadict["location_id"].append( location_id )
        sl_datadict["station_type"].append( station_type )
    sl_df = pd.DataFrame.from_dict(sl_datadict)
    sl_df = sl_df.reindex(columns=sl_colnames)
    
    ###############################################################
    ## Write the dataframes to a .xlsx file with multiple sheets ##
    ###############################################################
    XLSX_OUTPUTS_FOR_ICM = "icm_input_workbook.xlsx"
    updated_XLSX_path = path_to_foricm_outputs / XLSX_OUTPUTS_FOR_ICM
    dfs = {
        ELECTRIC_VEHICLE_TYPES_BASE_NAME: dict_with_uf_dataframes[ELECTRIC_VEHICLE_TYPES_BASE_NAME],
        CHARGER_TYPES_BASE_NAME: dict_with_uf_dataframes[CHARGER_TYPES_BASE_NAME],
        STATION_CONFIGURATION_BASE_NAME: sedf,
        DWELL_EVENTS_BASE_NAME: dwellevents_df,
        LOCATIONS_BASE_NAME: dict_with_uf_dataframes[LOCATIONS_BASE_NAME],
        STATION_LOCATIONS_BASE_NAME: sl_df
    }
    dfs_keys_ordered = [
        ELECTRIC_VEHICLE_TYPES_BASE_NAME,
        CHARGER_TYPES_BASE_NAME,
        STATION_CONFIGURATION_BASE_NAME,
        DWELL_EVENTS_BASE_NAME,
        LOCATIONS_BASE_NAME,
        STATION_LOCATIONS_BASE_NAME
    ]
    with pd.ExcelWriter(updated_XLSX_path) as writer:
        for name in dfs_keys_ordered:
            dfs[name].to_excel(writer, sheet_name=name, index=False)


def find_location_closest_to_latlon( locations_dict, lat, lon ):
    locslength = len( locations_dict["location_id"] )
    min_so_far_dist_miles = 99999999999.0
    min_index_so_far = -1
    for i in range(0,locslength):
        lon1 = locations_dict["longitude"][i]
        lat1 = locations_dict["latitude"][i]
        lon2 = lon
        lat2 = lat
        this_dist_miles = arcDistanceOnEarthSphere( lon1, lat1, lon2, lat2 )
        if( this_dist_miles < min_so_far_dist_miles ):
            min_so_far_dist_miles = this_dist_miles
            min_index_so_far = i
    if( min_index_so_far < 0 or min_index_so_far >= locslength ):
        return (
            0,
            0,
            "ErrorShortName",
            "ErrorLongName"
        )
    else:
        return (
            min_index_so_far,
            locations_dict["location_id"][min_index_so_far],
            locations_dict["short_description"][min_index_so_far],
            locations_dict["long_description"][min_index_so_far]
        )

def convert_seconds_to_DDHHMMSS( total_seconds ):
    days    = int( total_seconds // 86400 )
    hours   = int( (total_seconds % 86400) // 3600 )
    minutes = int( (total_seconds % 3600) // 60 )
    seconds = int( total_seconds % 60 )
    formatted = f"{days:02}:{hours:02}:{minutes:02}:{seconds:02}"
    return formatted

def convert_fleet_route_details_dataframe_to_user_facing_version( orig_filtered_df, fleet_vehicles_df, locations_df ):
    
    ##### assumed columns of input:
    # CE_class_id,
    # CE_class_name,
    # itinerary_name,
    # cdm_waypoint_id,
    # cdm_location_id,
    # waypoint_type,
    # latitude,
    # longitude,
    # time_sec,
    # distance_so_far_miles,
    # distance_just_traveled_miles,
    # soc,
    # charge_event_occured,
    # battery_energy_change_kWh,
    # EVSE_type,
    # itinerary_status
    
    ##### columns of output
    # vehicle_id
    # vehicle_type
    # time
    # arrival_or_departure
    # location_id
    # location_short_description
    # distance_so_far_miles
    # distance_just_traveled_miles
    # soc_percent
    # battery_energy_change_kWh
    # charge_event_occured
    # charger_type
    # route_status
    
    orig_filtered_dict = orig_filtered_df.to_dict(orient="list")
    fleet_vehicles_dict = fleet_vehicles_df.to_dict(orient="list")
    locations_dict = locations_df.to_dict(orient="list")
    vehicle_id_to_vehicle_type_map = fleet_vehicles_df.set_index("vehicle_id")["vehicle_type"].to_dict()
    
    new_dict = dict()
    TIME_DDHHMMSS_COL_NAME = "time (DD:HH:MM:SS)"
    new_colunns = [
        "vehicle_id",
        "vehicle_type",
        TIME_DDHHMMSS_COL_NAME,
        "arrival_or_departure",
        "location_id",
        "location_short_description",
        "distance_so_far_miles",
        "distance_just_traveled_miles",
        "soc_percent",
        "battery_energy_change_kWh",
        "charge_event_occured",
        "charger_type",
        "route_status"
    ]
    
    cdm_loc_id_to_locdata_map = dict()
    for j in range(0,len(orig_filtered_df)):
        cdm_location_id = orig_filtered_dict["cdm_location_id"][j]
        lat = orig_filtered_dict["latitude"][j]
        lon = orig_filtered_dict["longitude"][j]
        cdm_loc_id_to_locdata_map[cdm_location_id] = find_location_closest_to_latlon(locations_dict,lat,lon)
    
    new_dict["vehicle_id"] = orig_filtered_dict["itinerary_name"]
    new_dict["vehicle_type"] = [ vehicle_id_to_vehicle_type_map[vehid] for vehid in orig_filtered_dict["itinerary_name"] ]
    new_dict[TIME_DDHHMMSS_COL_NAME] = [ convert_seconds_to_DDHHMMSS(x) for x in orig_filtered_dict["time_sec"] ]
    new_dict["arrival_or_departure"] = [ x[14:] for x in orig_filtered_dict["waypoint_type"] ]
    new_dict["location_id"] = [ cdm_loc_id_to_locdata_map[x][1] for x in orig_filtered_dict["cdm_location_id"] ]
    new_dict["location_short_description"] = [ cdm_loc_id_to_locdata_map[x][2] for x in orig_filtered_dict["cdm_location_id"] ]
    new_dict["distance_so_far_miles"] = orig_filtered_dict["distance_so_far_miles"]
    new_dict["distance_just_traveled_miles"] = orig_filtered_dict["distance_just_traveled_miles"]
    new_dict["soc_percent"] = [ 100.0*x for x in orig_filtered_dict["soc"] ]
    new_dict["battery_energy_change_kWh"] = orig_filtered_dict["battery_energy_change_kWh"]
    new_dict["charge_event_occured"] = orig_filtered_dict["charge_event_occured"]
    new_dict["charger_type"] = orig_filtered_dict["EVSE_type"]
    new_dict["route_status"] = [ x[12:] for x in orig_filtered_dict["itinerary_status"] ]

    newdf = pd.DataFrame.from_dict(new_dict)
    newdf = newdf.reindex(columns=new_colunns)
    
    return newdf
























































##    
