# Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import pandas as pd
import numpy
import math
import json








# Calculate distance using the Haversine Formula
# Special thanks to https://community.esri.com/t5/coordinate-reference-systems-blog/distance-on-a-sphere-the-haversine-formula/ba-p/902128
# Returns value in miles.
def arcDistanceOnEarthSphere( lon1, lat1, lon2, lat2 ):
    # NOTE: lon1, lat1, lon2, lat2 coordinates in decimal degrees (e.g. 2.89078, 12.79797)
    R = 6371000  # radius of Earth in meters
    phi_1 = numpy.deg2rad(lat1)
    phi_2 = numpy.deg2rad(lat2)
    delta_phi = numpy.deg2rad(lat2 - lat1)
    delta_lambda = numpy.deg2rad(lon2 - lon1)
    a = numpy.sin(delta_phi / 2.0)**2 + numpy.cos(phi_1) * numpy.cos(phi_2) * numpy.sin(delta_lambda / 2.0)**2
    c = 2 * numpy.arctan2( numpy.sqrt(a), numpy.sqrt(1 - a) )
    meters = R * c  # output distance in meters
    miles = meters*100/2.54/12/5280
    return miles






####
#### Hard-code build an "electric_vehicle_types.csv" file.
####
evt_data = dict({
    "vehicle_type": [
        "delivery_van_50",
        "delivery_van_70",
        "delivery_van_90"
    ],
    "battery_size_kWh": [
        50.0,
        70.0,
        90.0
    ],
    "efficiency_miles_per_kWh": [
        2.5,
        2.3,
        2.1
    ]
})
evt_col_names = [
    "vehicle_type",
    "battery_size_kWh",
    "efficiency_miles_per_kWh"
]
evtdfout = pd.DataFrame.from_dict(evt_data)
evtdfout = evtdfout.reindex(columns=evt_col_names)
evtdfout.to_csv("outputs/electric_vehicle_types.csv", index=False)








####
#### Hard-code build an "charger_types.csv" file.
####
cht_data = dict({
    "charger_type": [
        "L2_17280W",
        "dcfc_50kW",
        "xfc_350kW"
    ],
    "charger_level": [
        "L2",
        "DCFC",
        "DCFC"
    ],
    "charger_phase_connection": [
        1,
        3,
        3
    ],
    "AC/DC_power_limit_kW": [
        15.8976,
        50.0,
        350.0
    ],
    "AC/DC_voltage_limits_V": [
        -1,
        500,
        700
    ],
    "AC/DC_current_limit_A": [
        -1,
        125,
        500
    ],
    "standby_real_power_kW": [
        0,
        0.1,
        0.17
    ],
    "standby_reactive_power_kVAR": [
        0,
        -0.59,
        -0.445
    ]
})
cht_col_names = [
    "charger_type",
    "charger_level",
    "charger_phase_connection",
    "AC/DC_power_limit_kW",
    "AC/DC_voltage_limits_V",
    "AC/DC_current_limit_A",
    "standby_real_power_kW",
    "standby_reactive_power_kVAR"
]
chtdfout = pd.DataFrame.from_dict(cht_data)
chtdfout = chtdfout.reindex(columns=cht_col_names)
chtdfout.to_csv("outputs/charger_types.csv", index=False)















####
#### Hard-code build an "fleet_vehicles.csv" file.
####
fv_data = dict({
    "vehicle_id": [],
    "vehicle_type": [],
    "start_SOC_percent": []
})
fv_col_names = [
    "vehicle_id",
    "vehicle_type",
    "start_SOC_percent"
]
num_vehicles = 50
probabilities_vehicle_types = dict({
    "delivery_van_50": 0.45,
    "delivery_van_70": 0.35,
    "delivery_van_90": 0.20
})
probabilities_evtype_to_minmaxprobval_map = dict()
prev_prob_sum = 0.0
total_sum = 0.0
for evtype in probabilities_vehicle_types:
    p0 = prev_prob_sum
    p1 = prev_prob_sum + probabilities_vehicle_types[evtype]
    total_sum +=  probabilities_vehicle_types[evtype]
    probabilities_evtype_to_minmaxprobval_map[ evtype ] = (p0,p1)
    prev_prob_sum = p1
if( numpy.abs( total_sum - 1.0 ) > 1e-7 ):
    print("ERROR: probabilities don't add to one.")
    exit(1)
for i in range(0,num_vehicles):
    fv_data["vehicle_id"].append( i+1 )
    r0 = numpy.random.rand()
    for evtype in probabilities_evtype_to_minmaxprobval_map:
        p0 = probabilities_evtype_to_minmaxprobval_map[evtype][0]
        p1 = probabilities_evtype_to_minmaxprobval_map[evtype][1]
        if( r0 >= p0 and r0 < p1 ):
            fv_data["vehicle_type"].append( evtype )
            break
    r1 = numpy.random.rand()
    start_soc = 100*( 0.4 + 0.5*r1 )
    fv_data["start_SOC_percent"].append( start_soc )
fvdfout = pd.DataFrame.from_dict(fv_data)
fvdfout = fvdfout.reindex(columns=fv_col_names)
fvdfout.to_csv("outputs/fleet_vehicles.csv", index=False)

















### 
###  Build 'locations.csv' from input files.
###

## Load the 'public_libraries.csv' file.
df1_pl = pd.read_csv( "inputs/public_libraries.csv", keep_default_na = False, index_col = False )

## Load the 'post_offices.csv' file.
df2_po = pd.read_csv( "inputs/post_offices.csv", keep_default_na = False, index_col = False )

## Load the "grocery_stores.csv" file.
df3_gs = pd.read_csv( "inputs/grocery_stores.csv", keep_default_na = False, index_col = False )

## Load the "charging_stations.csv" file
df4_cs = pd.read_csv( "inputs/charging_stations.csv", keep_default_na = False, index_col = False )

## Output a "Locations" file with each of these.
loc_data = dict()
column_names = [
    "location_id",
    "latitude",
    "longitude",
    "short_description",
    "long_description"
]
for colname in column_names:
    loc_data[colname] = []

## Helper ##
def loop_over_each_row_of_df_with_callback( df, callback ):
    # Looping over each row.
    for i in range(0,len(df)):
        row = df.iloc[[i]]
        callback(i,row)

location_id_counter = 1
LOCTYPENAME = ""
stations_location_ids_list = []
delivery_location_ids_list = []

def callback_00( i, row ):
    global location_id_counter
    #name,address,city,state,zip,latitude,longitude
    name = str(row["name"].item())
    address = str(row["address"].item())
    city = str(row["city"].item())
    state = str(row["state"].item())
    zip = str(row["zip"].item())
    latitude = float(row["latitude"].item())
    longitude = float(row["longitude"].item())
    loc_data["location_id"].append( location_id_counter )
    loc_data["latitude"].append( latitude )
    loc_data["longitude"].append( longitude )
    loc_data["short_description"].append( LOCTYPENAME+"_"+name.replace(" - ","_").replace("-","_").replace(" ", "_").replace(",",";")+"_"+address.replace(" ", "_").replace(",",";") )
    loc_data["long_description"].append( LOCTYPENAME+": "+(name.replace(",",";")+" at "+address.replace(",",";")+" "+city+" "+state+" "+zip).replace("  "," ") )
    if( LOCTYPENAME == "Charging" ):
        stations_location_ids_list.append( location_id_counter )
    else:
        delivery_location_ids_list.append( location_id_counter )
    location_id_counter += 1

LOCTYPENAME = "Library"
loop_over_each_row_of_df_with_callback( df1_pl, callback_00 )

LOCTYPENAME = "PostOffice"
loop_over_each_row_of_df_with_callback( df2_po, callback_00 )

LOCTYPENAME = "Grocery"
loop_over_each_row_of_df_with_callback( df3_gs, callback_00 )

LOCTYPENAME = "Charging"
loop_over_each_row_of_df_with_callback( df4_cs, callback_00 )

locdfout = pd.DataFrame.from_dict(loc_data)
locdfout = locdfout.reindex(columns=column_names)
locdfout.to_csv("outputs/locations.csv", index=False)












### 
###  Build 'trips.csv' by
###      (*) randomly selecting locations until all locations are used-up, and then starting over.
###      (*) each vehicle will travel for 4 weeks from location to location to location, during daylight hours.
###      (*) There are two "home base" locations, with 25 vehicles each, but only 10 L2 chargers at each location.
###      (*) vehicles go to home base at the end of their day
###      (*) vehicles stop at destinations for: { 10 minutes or for 25 minutes or 60 minutes or 120 minutes }.
###      (*) A small set of non-home-destinations have a plug-in-as-long-as-you-want 350 kW chargers, but only a few
###      (*) There are 10 public 350 kW EV charging stations in town to drive to out-of-their-way to charge if needed.
###

trips_data = dict()
trips_column_names = [
    "vehicle_id",
    "departure_location_id",
    "departure_time",
    "arrival_location_id",
    "arrival_time"
]
for colname in trips_column_names:
    trips_data[colname] = []

homebases = [52,53]
all_vehicle_ids = fvdfout["vehicle_id"].to_list()
locid_to_lon_map = locdfout.set_index("location_id")["longitude"].to_dict()
locid_to_lat_map = locdfout.set_index("location_id")["latitude"].to_dict()

# Keep track of how many times each location is visited
locid_to_n_times_visited = dict()
# Keep track of how long a vehicle is at each location
locid_to_time_visited_hrs = dict()


# -- helper function --
def travel_time_hrs_between_loc_ids( loc_id_0, loc_id_1 ):
    ## Travel time:  Time it takes to travel 2x the as-the-crow-flies distance at 30 miles/hr,
    ##          OR IN OTHER WORDS:  4x the number of as-the-crow-flies miles, but in minutes.
    lon0 = locid_to_lon_map[ loc_id_0 ]
    lat0 = locid_to_lat_map[ loc_id_0 ]
    lon1 = locid_to_lon_map[ loc_id_1 ]
    lat1 = locid_to_lat_map[ loc_id_1 ]
    crowflies_dist_miles = arcDistanceOnEarthSphere( lon0, lat0, lon1, lat1 )
    ## Never compute a travel time that is lower than 2 minutes.
    travel_time_minutes = float(numpy.min([
        4.0 * crowflies_dist_miles,
        2.0
    ]))
    travel_time_hours = travel_time_minutes / 60.0
    return travel_time_hours

# -- helper function --
def remove_each_instance_of_item_from_list( thelist, item ):
    while( item in thelist ):
        thelist.remove(item)

# -- helper function --
def refill_list( thelist ):
    thelist.clear()
    for x in delivery_location_ids_list:
        thelist.append(x)

# -- helper function --
def draw_location_from_list_without_replacement( locidslist, excludelocidslist ):
    all_locidslist_in_exclude = True
    for item in locidslist:
        if( item not in excludelocidslist ):
            all_locidslist_in_exclude = False
            break
    if( len(locidslist) == 0 or all_locidslist_in_exclude ):
        refill_list( locidslist )
    while( True ):
        random_index = int( numpy.floor( numpy.random.rand() * len(locidslist) ) )
        selected_loc_id = locidslist[random_index]
        if( selected_loc_id not in excludelocidslist ):
            break
    remove_each_instance_of_item_from_list( locidslist, selected_loc_id )
    return selected_loc_id

# -- helper function --
def decide_dwell_time_hrs():
    # 50-50 chance of being a short or long dwell time
    # If short, then randomly distributed between 5 minutes and 15 minutes
    # If long, then randomly distributed between 15 minutes and 2.0 hrs
    r1 = numpy.random.rand()
    r2 = numpy.random.rand()
    if( r1 < 0.5 ):
        time_minutes = 5 + 10*r2
        time_hrs = time_minutes/60.0
    else:
        time_hrs = 0.25 + 1.75*r2
    return time_hrs

# -- helper function --
def hoursfloat_to_hrs_min_sec( hrsfloat ):
    total_seconds = round(hrsfloat * 3600)
    hours, remainder_seconds_after_hours = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder_seconds_after_hours, 60)
    return int(hours), int(minutes), int(seconds)


for vehicle_id in all_vehicle_ids:
    
    # Select the home-base location id.
    homebase_loc_id = homebases[ int(vehicle_id) % 2 ]
    excludelocidslist = homebases
    # Make the list of all possible location ids to travel to
    loc_ids_to_choose_from = []
    refill_list( loc_ids_to_choose_from )
    # Decide the start and end times of the day
    earliest_start_time = 7.5
    end_of_day_cut_off_time = 16.5
    dt_start = datetime(2027, 4, 5, 8, 0, 0 )
    
    ## Loop for four weeks of days, but just weekdays.
    for day_index in [ 0,1,2,3,4, 7,8,9,10,11, 14,15,16,17,18, 21,22,23,24,25 ]:
    
        # Initialize variables that get updated as we create travel events.
        curr_time_hrs = earliest_start_time + numpy.random.rand()
        curr_loc_id = homebase_loc_id
    
        #####################
        ## For each day, select a new location over and over,
        ## choose travel time
        ## choose dwell time
        ## If it's near end-of-day, then go back to home-base until next morning between 7:30 and 8:30 AM
        ## continue until we've reached end of 5-days [[MAYBE: start again on the following monday?]]
        ##
        ## If 'loc_ids_to_choose_from' is empty, then fill it up again.
        #
        while( curr_time_hrs < end_of_day_cut_off_time ):
            # Pick a destination
            dest_loc_id = draw_location_from_list_without_replacement( loc_ids_to_choose_from, excludelocidslist+[curr_loc_id] )
            # Figure out the travel time
            travel_time_hrs = travel_time_hrs_between_loc_ids( curr_loc_id, dest_loc_id )
            # Figure out the dwell time.
            dwell_time_hrs = decide_dwell_time_hrs()
            
            # Update dictionaries tracking how many times and how long a location is visited.
            if( dest_loc_id not in locid_to_n_times_visited ):
                locid_to_n_times_visited[dest_loc_id] = 0
            if( dest_loc_id not in locid_to_time_visited_hrs ):
                locid_to_time_visited_hrs[dest_loc_id] = 0.0
            locid_to_n_times_visited[dest_loc_id] += 1
            locid_to_time_visited_hrs[dest_loc_id] += dwell_time_hrs
            
            # Convert departure and arrival times to datetime objects.
            hrs0,min0,sec0 = hoursfloat_to_hrs_min_sec( curr_time_hrs )
            hrs1,min1,sec1 = hoursfloat_to_hrs_min_sec( curr_time_hrs + travel_time_hrs )
            dt_departure = datetime(dt_start.year, dt_start.month, dt_start.day, hrs0, min0, sec0 ) + timedelta(days=day_index)
            dt_arrival = datetime(dt_start.year,  dt_start.month, dt_start.day, hrs1, min1, sec1 ) + timedelta(days=day_index)
            
            ########################
            ## Save the next trip ##
            ########################
            # vehicle_id, departure_location_id, departure_time, arrival_location_id, arrival_time
            trips_data["vehicle_id"].append(
                vehicle_id
            )
            trips_data["departure_location_id"].append(
                curr_loc_id
            )
            trips_data["departure_time"].append(
                dt_departure
            )
            trips_data["arrival_location_id"].append(
                dest_loc_id
            )
            trips_data["arrival_time"].append(
                dt_arrival
            )
            
            ## Reset for the next loop:
            curr_time_hrs = curr_time_hrs + travel_time_hrs + dwell_time_hrs
            curr_loc_id = dest_loc_id
        
        
        #####################################################
        ## Now, add one extra to go back to the home base. ##
        #####################################################
        # Pick a destination
        dest_loc_id = homebase_loc_id
        # Figure out the travel time
        travel_time_hrs = travel_time_hrs_between_loc_ids( curr_loc_id, dest_loc_id )

        # Convert departure and arrival times to datetime objects.
        hrs0,min0,sec0 = hoursfloat_to_hrs_min_sec( curr_time_hrs )
        hrs1,min1,sec1 = hoursfloat_to_hrs_min_sec( curr_time_hrs + travel_time_hrs )
        dt_departure = datetime(dt_start.year, dt_start.month, dt_start.day, hrs0, min0, sec0 ) + timedelta(days=day_index)
        dt_arrival = datetime(dt_start.year,  dt_start.month, dt_start.day, hrs1, min1, sec1 ) + timedelta(days=day_index)

        ########################
        ## Save the next trip ##
        ########################
        # vehicle_id, departure_location_id, departure_time, arrival_location_id, arrival_time
        trips_data["vehicle_id"].append(
            vehicle_id
        )
        trips_data["departure_location_id"].append(
            curr_loc_id
        )
        trips_data["departure_time"].append(
            dt_departure
        )
        trips_data["arrival_location_id"].append(
            dest_loc_id
        )
        trips_data["arrival_time"].append(
            dt_arrival
        )

## Get the list of locations ordered by how many times visited and time visited.
highest_to_lowest_n_times_visited_locations_ordered = sorted(locid_to_n_times_visited, key=locid_to_n_times_visited.get, reverse=True)
highest_to_lowest_duration_visited_locations_ordered = sorted(locid_to_time_visited_hrs, key=locid_to_time_visited_hrs.get, reverse=True)

### Write the trips.csv to disk.
tripsdfout = pd.DataFrame.from_dict(trips_data)
tripsdfout = tripsdfout.reindex(columns=trips_column_names)
tripsdfout.to_csv("outputs/trips.csv", index=False)
  










### 
###  Build 'dwell_charging.csv'
###
# location_id,charger_type,number_of_ports
dwch_data = dict()
dwch_column_names = [
    "location_id",
    "charger_type",
    "number_of_ports"
]
for colname in dwch_column_names:
    dwch_data[colname] = []
N_top_locations = 5
dwell_ch_locations = list(
    set(
        homebases
    ).union(
        set(
            highest_to_lowest_n_times_visited_locations_ordered[0:N_top_locations]
        ).union(
            set(
                highest_to_lowest_duration_visited_locations_ordered[0:N_top_locations]
            )
        )
    )
)
for loc_id in dwell_ch_locations:
    dwch_data["location_id"].append( loc_id )
    if( loc_id in homebases ):
        dwch_data["charger_type"].append( "L2_17280W" )
        dwch_data["number_of_ports"].append( 25 )
    else:
        r1 = numpy.random.rand()
        if( r1 < 0.5 ):
            dwch_data["charger_type"].append( "L2_17280W" )
            dwch_data["number_of_ports"].append( 8 )
        else:
            dwch_data["charger_type"].append( "dcfc_50kW" )
            dwch_data["number_of_ports"].append( 4 )
### Write the dwell_charging.csv to disk.
dwchdfout = pd.DataFrame.from_dict(dwch_data)
dwchdfout = dwchdfout.reindex(columns=dwch_column_names)
dwchdfout.to_csv("outputs/dwell_charging.csv", index=False)








### 
###  Build 'midroute_charging.csv'
###
# location_id,charger_type,number_of_ports
mrch_data = dict()
mrch_column_names = [
    "location_id",
    "charger_type",
    "number_of_ports"
]
for colname in mrch_column_names:
    mrch_data[colname] = []
for loc_id in stations_location_ids_list:
    mrch_data["location_id"].append( loc_id )
    mrch_data["charger_type"].append( "xfc_350kW" )
    mrch_data["number_of_ports"].append( 10 )
### Write the dwell_charging.csv to disk.
mrchdfout = pd.DataFrame.from_dict(mrch_data)
mrchdfout = mrchdfout.reindex(columns=mrch_column_names)
mrchdfout.to_csv("outputs/midroute_charging.csv", index=False)







### 
###  Output them all as a .xlsx file.   "routes_inputs_example_03_50delivery_virginia.xlsx"
###
###
###
with pd.ExcelWriter("outputs/routes_inputs_example_03_50delivery_virginia.xlsx") as writer:
    evtdfout.to_excel(writer, sheet_name="Electric_Vehicle_Types", index=False)
    chtdfout.to_excel(writer, sheet_name="Charger_Types", index=False)
    fvdfout.to_excel(writer, sheet_name="Fleet_Vehicles", index=False)
    locdfout.to_excel(writer, sheet_name="Locations", index=False)
    tripsdfout.to_excel(writer, sheet_name="Trips", index=False)
    dwchdfout.to_excel(writer, sheet_name="Dwell_Charging", index=False)
    mrchdfout.to_excel(writer, sheet_name="Midroute_Charging", index=False)



