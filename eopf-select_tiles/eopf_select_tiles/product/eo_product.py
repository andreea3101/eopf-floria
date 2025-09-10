import ast
import xarray as xr
import numpy as np
import json
from pathlib import Path

class SelectTilesProduct:
    def __init__(self, zones_file: Path, ROI: str, output_dir: Path):
        self.zones_file = zones_file
        self.ROI = ROI
        self.output_dir = output_dir

        # Output files
        self.output_zones_file = self.output_dir / "zones.txt"
        self.output_nb_file = self.output_dir / "nb_zones.txt"

    def search_zones(self):
        ds_zones = xr.open_dataset(self.zones_file)

        lats = ds_zones['latitudes'].values
        lons = ds_zones['longitudes'].values

        lat_min, lon_min, lat_max, lon_max = ast.literal_eval(self.ROI)[0]

        mask = (
            (lats >= lat_min) & (lats <= lat_max) &
            (lons >= lon_min) & (lons <= lon_max)
        )

        valid_indices = np.where(mask)
        if len(valid_indices[0]) == 0 or len(valid_indices[1]) == 0:
            return []

        south_north_min = int(np.min(valid_indices[0]))
        south_north_max = int(np.max(valid_indices[0]))
        west_east_min = int(np.min(valid_indices[1]))
        west_east_max = int(np.max(valid_indices[1]))

        ds_roi = ds_zones.sel(
            south_north=slice(south_north_min, south_north_max),
            west_east=slice(west_east_min, west_east_max)
        )

        return np.unique(ds_roi["zone_name"].values).tolist()

    def run(self):
        list_zones = self.search_zones()
        self.output_dir.mkdir(parents=True, exist_ok=True)

        with open(self.output_zones_file, 'w') as f:
            json.dump(list_zones, f)

        with open(self.output_nb_file, 'w') as f:
            f.write(str(len(list_zones)))

        print(f"Zones saved to {self.output_zones_file}, count saved to {self.output_nb_file}")
