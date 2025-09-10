import ast
import netCDF4
import xarray as xr
import argparse
import numpy as np

zones_file="{{inputs.parameters.config-dir}}/{{inputs.parameters.config-file}}"
ROI="{{inputs.parameters.roi}}"

def search_zones(zones_file, ROI):
    # Ouvrir le fichier NetCDF
    ds_zones = xr.open_dataset(zones_file)

    # Récupérer les latitudes et longitudes
    lats = ds_zones['latitudes'].values  # shape: (south_north, west_east)
    lons = ds_zones['longitudes'].values  # shape: (south_north, west_east)

    # Lire la région d'intérêt (ROI)
    lat_min, lon_min, lat_max, lon_max = ast.literal_eval(ROI)

    # Créer un masque pour savoir où se trouve la ROI dans les coordonnées
    mask = (
        (lats >= lat_min) & (lats <= lat_max) &
        (lons >= lon_min) & (lons <= lon_max)
    )

    # Trouver les indices des lignes et colonnes qui matchent la ROI
    valid_indices = np.where(mask)
    if len(valid_indices[0]) == 0 or len(valid_indices[1]) == 0:
        return []

    south_north_min = int(np.min(valid_indices[0]))
    south_north_max = int(np.max(valid_indices[0]))
    west_east_min = int(np.min(valid_indices[1]))
    west_east_max = int(np.max(valid_indices[1]))

    # Extraire la sous-région avec sel, en utilisant les dimensions indexées
    ds_roi = ds_zones.sel(
        south_north=slice(south_north_min, south_north_max),
        west_east=slice(west_east_min, west_east_max)
    )

    # Extraire les noms de zones uniques dans cette région
    list_zones = np.unique(ds_roi["zone_name"].values)
    return list_zones.tolist()

if __name__ == "__main__":
    list_zones = search_zones(zones_file, ROI)
    ### list_zones est la variable à renvoyer au niveau workflow
    with open('/tmp/zones.txt', 'w') as f:
        f.write(list_zones)
    with open('/tmp/nb_zones.txt', 'w') as f:
        f.write(len(list_zones))
