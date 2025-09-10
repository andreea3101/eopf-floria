import os
import ast
import numpy as np
import xarray as xr
import argparse
import json
import zipfile
import pickle
from catboost import CatBoostRegressor
parser = argparse.ArgumentParser()
parser.add_argument("--weather_file", type= str, help = '/data/prepro_meteo.nc')
parser.add_argument("--sat_file", type= str, help = '/data/prepro_sat.nc')
parser.add_argument("--model_folder_zip", type= str, help = '/data/models.zip')
parser.add_argument("--config_file", type= str, help = '/data/config.json')
parser.add_argument("--output_infered", type= str, help = '/data/infered_data.nc')
args =parser.parse_args()

def find_closest_index(lat, lon, lats, lons):
    """Finds the index of the closest point in 2D arrays of latitudes and longitudes.
        Args:
        - lat (float): The latitude of the target location.
        - lon (float): The longitude of the target location.
        - lats (np.ndarray): A 2D array of latitudes.
        - lons (np.ndarray): A 2D array of longitudes.
        Returns:
        Tuple[int, int]: A tuple (i, j) where i is the index of the latitude and j is the index of the longitude in the arrays that corresponds to the closest point to the given latitude and longitude.
    """
    # Calculate squared differences in latitudes and longitudes
    delta_lats = (lats - lat) ** 2
    delta_lons = (lons - lon) ** 2
    # Calculate sum of squared differences
    distance_squared = delta_lats + delta_lons
    # Find the index of the minimum distance squared
    x, y = np.unravel_index(np.argmin(distance_squared), lats.shape)
    return x, y
    
def recover_ml_input_raster(ds_meteo,ds_sat,lat,lon) :
    """
    Recovers raster data for machine learning input based on meteorological and satellite data.
    Args:
    - ds_meteo (xr.Dataset): The meteorological data set.
    - ds_sat (xr.Dataset): The satellite data set.
    - AOT (xr.DataArray): Aerosol Optical Thickness data.
    - lat (float): Latitude of the target location.
    - lon (float): Longitude of the target location.
    Returns:
    list: A list containing the machine learning input raster data.
    """
    ilatw = (np.abs(lats_weather - lat)).argmin()
    ilonw = (np.abs(lons_weather - lon)).argmin()
    ml_input_raster=[]
    for var_dict in config["variable_order"] :
        if var_dict["data_type"] == "meteo" :
            if var_dict["isobaricInhPa"] !="None" :
                # Trouver l'indice correspondant à 'isobaricInhPa' souhaité
                isobaric_values = ds_meteo.variables['isobaricInhPa'][:]
                index_isobaric = np.where(isobaric_values == var_dict["isobaricInhPa"])[0][0]
                ml_input_raster.append(ds_meteo.variables[var_dict["var"]][0,index_isobaric,ilatw,ilonw].values.item())
            else :
                ml_input_raster.append(ds_meteo.variables[var_dict["var"]][0,0,ilatw,ilonw].values.item())
        elif var_dict["data_type"] == "sat" :
            AOT = ds_sat.sel(longitude=lon, latitude=lat, method='nearest').variables[var_dict["var"]].values.item()
            ml_input_raster.append(AOT)
    return ml_input_raster, AOT
    
def recover_nearest_model(lat,lon) :
    """
    Recovers the nearest model based on the given latitude and longitude.
    Args:
    - lat (float): Latitude of the target location.
    - lon (float): Longitude of the target location.
    Returns:
    sklearn model object: The model corresponding to the nearest location.
    """
    ilatm,ilonm = find_closest_index(lat,lon,lats_models,lons_models)
    latm = lats_models[ilatm,ilonm]
    lonm = lons_models[ilatm,ilonm]
    path_model = os.path.join("models","model_" +str(latm)+"_" +str(lonm)+".pkl")
    if os.path.exists(path_model) :
    	with open(path_model, "rb") as f:
            model = pickle.load(f)
    else :
    	print(f"model file doesn't exist :{path_model}")
    	return None
    return model   
     
def write_data_to_netcdf(file_path, data_dict):
    """
    Writes data from a dictionary to a NetCDF file using lat and lon as dimensions.
    If the file doesn't exist, it creates it with dimensions and variables derived from the dictionary keys.
    Args:
    :param file_path: Path to the NetCDF file.
    :param data_dict: Dictionary containing lat, lon, and PM10 data to write.
    """
    # Convert lat, lon to unique sorted values
    latitudes = np.unique(data_dict['lat'])
    longitudes = np.unique(data_dict['lon'])
    # Create an xarray DataArray for PM10
    pm10_values = np.reshape(data_dict['PM10'], (len(latitudes), len(longitudes)))
    # Create a Dataset with lat and lon as dimensions
    ds = xr.Dataset(
        {
        "PM10": (["lat", "lon"], pm10_values)
        },
    coords={
        "lat": latitudes,
        "lon": longitudes
        }
    )
    # Save to NetCDF file
    ds.to_netcdf(file_path, mode='w')
    print(f'Data written to {file_path}')   
    
######################## MAIN #################################
#Unzip file
with zipfile.ZipFile(args.model_folder_zip, 'r') as zip_ref:
    zip_ref.extractall("./models")
print("Fichiers extraits dans ./models :")
for root, dirs, files in os.walk("./models"):
    for file in files:
        print(os.path.join(root, file))
#Read config file
with open(args.config_file, 'r') as f:
    config = json.load(f)
#Selection of ROI lat/lon   
with open("models/ROI.txt", 'r') as ROI_file:
    ROI = ast.literal_eval(ROI_file.read())
    lat_min, lon_min, lat_max, lon_max = ROI
#Read lat and lon file of IA models
with xr.open_dataset("./models/lat_lon.nc") as ll_file:
    lats_models = ll_file.variables["lat"].values
    lons_models = ll_file.variables["lon"].values
#Read lat lon of weather data
with xr.open_dataset(args.weather_file) as ds_meteo :
    dims_name = ds_meteo["sp"].dims[1:] # Récupérer automatiquement les noms des dimensions
    lats_weather = ds_meteo.variables[dims_name[0]].values
    lons_weather = ds_meteo.variables[dims_name[1]].values
    #Read lat lon of satellite data
    with xr.open_dataset(args.sat_file) as ds_sat:
        ds_roi = ds_sat.sel(latitude=slice(lat_min, lat_max), longitude=slice(lon_min, lon_max))
        lats_roi = ds_roi.variables['latitude'].values
        lons_roi = ds_roi.variables['longitude'].values
        # Initialize dictionary to collect data
        dim_lats = len(lats_roi)
        dim_lons = len(lons_roi)
        data_dict = {'lat': lats_roi, 'lon': lons_roi, 'PM10': [[np.nan] * dim_lons for _ in range(dim_lats)]}
        # Loop on satellite pixels
        for i,lat in enumerate(lats_roi):
            for j,lon in enumerate(lons_roi):           
                input_ds, AOT = recover_ml_input_raster(ds_meteo, ds_sat, lat, lon)
                
                if not np.isnan(AOT) :  #else data_dict['PM10'] stay np.nan
                    print(AOT)
                    try :
                        model = recover_nearest_model(lat, lon)
                        PM10_surface = model.predict(np.array(input_ds))
                    except Exception as e:
                        print(e)
                        continue
                    # Collect data
                    data_dict['PM10'][i][j] = PM10_surface

# Write all collected data to NetCDF
write_data_to_netcdf(args.output_infered, data_dict)	

