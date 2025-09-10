import numpy as np
import xarray as xr
import argparse
import json
import os

parser = argparse.ArgumentParser()
parser.add_argument("--weather_file", type= str, help = '/data/weather_data.nc')
parser.add_argument("--sat_file", type= str, help = '/data/sat_data.nc')
parser.add_argument("--config_file", type= str, help = '/data/config.json')
parser.add_argument("--output_meteo", type= str, help = '/data/preprocessed_data.nc')
parser.add_argument("--output_sat", type= str, help = '/data/preprocessed_data.nc')
args =parser.parse_args()

def rename_by_short_name(ds):

	for var in ds.variables :
		if 'GRIB_shortName' in ds[var].attrs:
			ds = ds.rename({var : ds[var].GRIB_shortName})
	return ds
	
def parse_metadata(ds_meteo,short_name) :
	ds_meteo.variables[short_name].attrs["GRIB_shortName"] = short_name

def add_pt(ds_meteo):
	"""Ajoute la température potentielle au dataset"""
	#Constantes 
	R_over_cp =  2./7.
	P0 =1000
	
	dims_name = ds_meteo["t"].dims # Récupérer automatiquement les noms des dimensions
	pt = ds_meteo["t"][0,:]*np.power(P0/ds_meteo.variables['isobaricInhPa'][:],R_over_cp)
	ds_meteo["pt"]= (dims_name,[pt])
	return ds_meteo
	
def add_blh(ds_meteo):
	"""Ajoute une colonne hauteur de la couche limite (blh) basé sur : bulk Richardson number (Rib), méthode adoptée par ERA5 pour diagnostiquer la PBLH avec un critère de seuil à 0.3 (0.22 conditions instables et 0.33 conditions stables)"""
	nb_levels = len(ds_meteo.variables['isobaricInhPa'])
	dims_name = ds_meteo["u"].dims # Récupérer automatiquement les noms des dimensions
	blh = np.full(np.shape(ds_meteo["u"])[2:], np.nan) # assuming (nb_lat,nb_lon)
	#Constantes
	theta_surf = ds_meteo["pt"][0][-1,:,:]
	g= 9.80665
	for level in range(nb_levels-1,-1,-1) :
		#Recover variables
		theta_z = ds_meteo['pt'][0][level,:,:]
		U_z =ds_meteo['u'][0][level,:,:]
		V_z = ds_meteo['v'][0][level,:,:]
		geopot_z = ds_meteo['z'][0][level,:,:]
		#Calcul
		top = geopot_z*(theta_z-theta_surf)
		bottom = (theta_z+theta_surf)/2 * (U_z**2 +V_z**2)
		Rib = top/bottom
		Rib_bool= Rib>=0.3
		# Mise à jour de blh pour les éléments satisfaisant la condition RIB >=0.3
		blh = np.where(np.isnan(blh) & Rib_bool, geopot_z/g, blh)
	#Add new variable
	blh_dims = dims_name[:1]+("surface",)+dims_name[2:]
	ds_meteo["blh"]= (blh_dims,[[blh]]) 
	
	return ds_meteo	
	
	
def add_sreh(ds_meteo):
    """Ajoute une colonne Humidité relative dans le ds_meteo en utilisant les colonnes t2m (Température 2 m) et d2m (Température dewpoint 2m)""" 
    # Température en degrés Celsius
    t=ds_meteo['t2m']-273.15
    # Température de point de rosée en degrés Celsius
    d=ds_meteo['d2m']-273.15
 
    # Constantes
    c=243.03
    b=17.625
 
    # Calcul de la pression de vapeur saturante à la température
    top=c*b*(d-t)
    bottom = (243.04+t)*(243.03+d)
 
    # Calcul de la pression partielle de la vapeur d'eau
    hu = np.exp(top/bottom)
 
    # Calcul de l'humidité relative
    humidity = (hu) * 100
    ds_meteo['sreh']=humidity
    return ds_meteo

def add_angstrom(ds_sat):
	log_ratio_AOT = np.log(AOT1 / AOT2)
	log_ratio_wvlgth = np.log(lambda1 / lambda2)
    
	return - log_ratio_AOT / log_ratio_wvlgth
#Open weather data
with open(args.config_file, 'r') as f:
	config = json.load(f)

with xr.open_dataset(args.weather_file) as ds_meteo:
	with xr.open_dataset(args.sat_file) as ds_sat:
		for function in config["function_order"] :
			if function == "rename_by_short_name" :
				ds_meteo = rename_by_short_name(ds_meteo)
				ds_sat = rename_by_short_name(ds_sat)
			elif function == "add_sreh" :
				ds_meteo = add_sreh(ds_meteo)
			elif function == "add_angstrom" :
				ds_sat = add_angstrom(ds_sat)
			elif function == "add_10si":
				si_data=np.sqrt( np.add( np.power(ds_meteo['10u'],2),np.power(ds_meteo['10v'],2)))
				ds_meteo = ds_meteo.assign(**{"10si" : si_data})
			elif function == "remove_10u" :
				ds_meteo = ds_meteo.drop_vars(['10u']) 
			elif function == "remove_10v" :
				ds_meteo = ds_meteo.drop_vars(['10v'])
			elif function== "add_blh" :
				ds_meteo = add_blh(ds_meteo)
			elif function== "add_pt" :
				ds_meteo = add_pt(ds_meteo)	
		
	#Save final ds in files
	ds_meteo.to_netcdf(args.output_meteo,"w")
	ds_sat.to_netcdf(args.output_sat,"w")
	
	
	

