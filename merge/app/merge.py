import xarray as xr
import argparse

def list_of_strings(arg):
    return arg.split(',')

parser = argparse.ArgumentParser()
parser.add_argument("--infered_file_list", type= list_of_strings, help = "/data/infered_zone_0.nc,/data/infered_zone_1.nc")
parser.add_argument("--output_file", type= str, help ="/home/amsellem/Documents/SCO_scripts/test_files/final_pm10.nc")
args =parser.parse_args()

print(args.infered_file_list)
# Lire tous les fichiers NetCDF dans la liste
datasets = [xr.open_dataset(file,engine="netcdf4") for file in args.infered_file_list]
print(datasets)
# Fusionner les datasets en utilisant xr.merge
merged_ds = xr.merge(datasets)

# Sauvegarder le dataset fusionné dans un nouveau fichier NetCDF
merged_ds.to_netcdf(args.output_file, mode='w')

print(f"Les données ont été fusionnées et écrites dans {args.output_file}")
