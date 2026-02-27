import subprocess
from pathlib import Path
import json

lat_min = None
lat_max = None
lon_min = None
lon_max = None

valid_LAT_MIN = False
while( not valid_LAT_MIN ):
    try:
        lat_min = float( input("Enter MINIMUM latitude (horizontal line furthest South): ") )
        if( lat_min >= -179.00 and lat_min < 179.00 ):
            valid_LAT_MIN = True
    except ValueError:
        print("Error: Longitude value not valid. Please enter a valid floating-point between -179.0 and 179.0.")

valid_LAT_MAX = False
while( not valid_LAT_MAX ):
    try:
        lat_max = float( input("Enter MAXIMUM latitude (horizontal line furthest North): ") )
        if( lat_max >= lat_min and lat_max < 179.00 ):
            valid_LAT_MAX = True
    except ValueError:
        print("Error: Longitude value not valid. Please enter a valid floating-point between "+str(lat_min)+" and 179.0.")

valid_LON_MIN = False
while( not valid_LON_MIN ):
    try:
        lon_min = float( input("Enter MINIMUM longitude (vertical line furthest West): ") )
        if( lon_min >= -179.00 and lon_min < 179.00 ):
            valid_LON_MIN = True
    except ValueError:
        print("Error: Longitude value not valid. Please enter a valid floating-point between -179.0 and 179.0.")

valid_LON_MAX = False
while( not valid_LON_MAX ):
    try:
        lon_max = float( input("Enter MAXIMUM longitude (vertical line furthest East): ") )
        if( lon_max >= lon_min and lon_max < 179.00 ):
            valid_LON_MAX = True
    except ValueError:
        print("Error: Longitude value not valid. Please enter a valid floating-point between "+str(lon_min)+" and 179.0.")


## Suggested input for surrounding just Utah:
 # Latitude min:    36.908
 # Latitude max:    42.083
 # Longitude min:   -114.161
 # Longitude max:   -108.9
print("")
print("")
print(" Latitude min:   ", lat_min )
print(" Latitude max:   ", lat_max )
print(" Longitude min:  ", lon_min )
print(" Longitude max:  ", lon_max )
print("")
print("")



###
### Ok, now run the commands to generate the maps data.
###

## Running from within the Docker container:
path_to_maps_folder = "/app/CalderaFleet/agent_itins_shared_read_only_data/map_data/vaMapCH"   ### <---- Should be the mounted directory
path_to_osrm_vehicle_profiles_folder = "/app/CalderaFleet/osrm-backend/profiles"
osrm_vehicle_profile_filename = "car.lua"
original_osm_pbf_file_name = "us-west-260224.osm.pbf"   ### <---- Ultimately will be input from the user 
new_map_base_name = "utah"                              ### <---- Ultimately will be input from the user 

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

command1 = ["osmium", "extract", "-b", minmaxlonlat_parameter_string, "-o", full_path_to_new_osm_base_name+".osm", full_path_to_original_osm_pbf_file]
command2 = ["osrm-extract",full_path_to_new_osm_base_name+".osm","-p",full_path_to_osrm_vehicle_profile_file]
command3 = ["osrm-contract","\""+full_path_to_new_osm_base_name+"\""]

print( " ".join(command1) )
result1 = subprocess.run(command1)

print( " ".join(command2) )
result2 = subprocess.run(command2)

print( " ".join(command3) )
result3 = subprocess.run(command3)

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

print("Done.")


