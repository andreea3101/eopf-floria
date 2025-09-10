import os
import numpy as np
import xarray as xr
import zipfile

########PARAMETRES#######
path = "/home/amsellem/Documents/SCO_scripts/test_files"
zones_file = "config_zone.nc"
ref_file = "lat_lon.nc"
model_folder_path = "/home/amsellem/Documents/SCO_scripts/test_files/models"
#########################

# Read the zones file using xarray 
ds_zones = xr.open_dataset(os.path.join(path, zones_file))
#Create zip folder by zone name
for zone in np.unique(ds_zones["zone_name"].values)[2:]:
    print(zone)
    ds_sample = ds_zones.where(ds_zones["zone_name"] == zone, drop=True)
    lats = ds_sample.variables['latitudes'].values
    lons = ds_sample.variables['longitudes'].values
    min_lat = np.min(lats)
    min_lon = np.min(lons)
    max_lat = np.max(lats)
    max_lon = np.max(lons)
    #Create ROI
    ROI = str([min_lat, min_lon, max_lat, max_lon])
    roi_file_path = os.path.join(path, "ROI.txt")
    with open(roi_file_path, "w") as roi_file:
        roi_file.write(ROI)
        
    #Zip the folder
    zip_file_path = os.path.join(path, zone + ".zip")
    with zipfile.ZipFile(zip_file_path, 'w') as zip_ref:
        zip_ref.write(os.path.join(path, ref_file), os.path.basename(ref_file))
        zip_ref.write(roi_file_path, "ROI.txt")
        
        #Put all the necessary models files in the folder
        print(np.shape(lats))
        for i in range(lats.shape[0]) : 
            for j in range(lats.shape[1]) :   # lat and lon have the same shapes
                lat = lats[i,j]
                lon = lons[i,j]
                model_file = os.path.join(model_folder_path, f"model_{lat}_{lon}.pkl")
                if os.path.exists(model_file):
                    zip_ref.write(model_file, os.path.basename(model_file))
                else :
                    print(f"model file {model_file} doesn't exist")


