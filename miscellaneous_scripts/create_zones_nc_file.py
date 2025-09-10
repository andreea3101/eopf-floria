import netCDF4
import numpy as np
import os

"""
Sript de creation du fichier de configuration NETCDF contenant le nom de la zone correspondante pour les points de grilles des modèles ML
"""

########PARAMETRES#######
path = "/home/amsellem/Documents/SCO_scripts/test_files"
ref_file = "lat_lon.nc"
output_filename = "config_zone.nc"
zone_template = "zone_"
#########################
batch_len = 100  # 100x100 = 10 000 modèles dans une zone
dtype_str =f"<U{len(zone_template)+3}"

# Ouvrir le fichier NetCDF de référence en mode lecture
src_dataset = netCDF4.Dataset(os.path.join(path, ref_file), 'r')
dim_lat = len(src_dataset.dimensions["south_north"])
dim_lon = len(src_dataset.dimensions["west_east"])
print(dim_lat, dim_lon)

# Créer le fichier NetCDF de sortie
ds_out = netCDF4.Dataset(os.path.join(path, output_filename), 'w')

# Copier les dimensions dans le fichier NetCDF de sortie
ds_out.createDimension('south_north', dim_lat)
ds_out.createDimension('west_east', dim_lon)

# Copier les variables de dimensions, si existantes
latitudes = ds_out.createVariable("latitudes", src_dataset.variables["lat"].datatype, ("south_north","west_east"))
latitudes[:] = src_dataset.variables["lat"][:]
longitudes = ds_out.createVariable("longitudes", src_dataset.variables["lon"].datatype, ("south_north","west_east"))
longitudes[:] = src_dataset.variables["lon"][:]

# Créer la variable zone_name avec un type de données compatible
zone_name_var = ds_out.createVariable('zone_name', str, ('south_north', 'west_east'))


# Parcourir les zones pour attribuer les noms
lat_min_index = 0
name_incr = 0
while lat_min_index <= dim_lat :
	lon_min_index = 0
	lat_max_index = min(lat_min_index + batch_len, dim_lat)
	while lon_min_index <= dim_lon :
	    print(f"lat : {lat_min_index},{lat_max_index}")
	    lon_max_index = min(lon_min_index + batch_len, dim_lon)
	    zone_name = zone_template + str(name_incr)
	    print(f"lon : {lon_min_index},{lon_max_index}")
	    print('########')
	    # Créer une matrice de type S1 pour la zone actuelle
	    zone_name_array = np.full((lat_max_index - lat_min_index, lon_max_index - lon_min_index), zone_name, dtype=dtype_str)
	    # Attribuer les valeurs de zone_name dans la variable du fichier NetCDF
	    zone_name_var[lat_min_index:lat_max_index, lon_min_index:lon_max_index] = zone_name_array
	    # Mettre à jour les variables incrémentales
	    name_incr += 1
	    lon_min_index += batch_len

	lat_min_index += batch_len
    
# Fermer les fichiers NetCDF
ds_out.close()
src_dataset.close()


# Lecture et affichage de la variable zone_name
ds_out = netCDF4.Dataset(os.path.join(path, output_filename), 'r')
zone_name_data = ds_out.variables['zone_name'][:]
print(zone_name_data)
ds_out.close()


	
