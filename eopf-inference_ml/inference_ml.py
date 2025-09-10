from pathlib import Path
import ast
import numpy as np
import xarray as xr
import json
import zipfile
import pickle
import logging
from eopf.product import EOContainer, EOProduct


class MLInferenceContainer(EOContainer):
    """CPM container for ML inference of PM10 based on weather and satellite data."""

    def __init__(self, name="ml_inference", input_dir=None, config_dir=None, output_dir=None, **kwargs):
        super().__init__(name=name, **kwargs)
        self.input_dir = Path(input_dir) if input_dir else None
        self.config_dir = Path(config_dir) if config_dir else None
        self.output_dir = Path(output_dir) if output_dir else None
        if self.output_dir:
            self.output_dir.mkdir(parents=True, exist_ok=True)

        # Setup logger
        self.logger = logging.getLogger(name)
        if not self.logger.hasHandlers():
            handler = logging.StreamHandler()
            formatter = logging.Formatter('[%(levelname)s] %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)

    def run_product(self):
        # --- Define raw paths ---
        weather_path = self.input_dir / "raw" / "AIRD_weather.nc"
        sat_path     = self.input_dir / "raw" / "AIRD_sat.nc"
        model_zip    = self.input_dir / "zone_0.zip"
        config_file  = self.config_dir / "conf-process.json"
        output_path  = self.output_dir / "AI_OUT_zone_0.nc"

        # --- EOProducts (metadata only) ---
        weather_file = EOProduct(name="weather_data", path=str(weather_path))
        sat_file     = EOProduct(name="sat_data", path=str(sat_path))
        output_file  = EOProduct(name="ml_output", path=str(output_path))

        # --- Extract models ---
        models_dir = Path("./models")
        models_dir.mkdir(exist_ok=True)
        with zipfile.ZipFile(model_zip, 'r') as zip_ref:
            zip_ref.extractall(models_dir)

        # --- Load config ---
        with open(config_file, 'r') as f:
            config = json.load(f)

        # --- Load ROI ---
        with open(models_dir / "ROI.txt", 'r') as f:
            lat_min, lon_min, lat_max, lon_max = ast.literal_eval(f.read())

        # --- Load model grid ---
        with xr.open_dataset(models_dir / "lat_lon.nc", engine="netcdf4") as ds_grid:
            lats_models = ds_grid["lat"].values
            lons_models = ds_grid["lon"].values

        # --- Load weather and satellite datasets ---
        with xr.open_dataset(weather_path, engine="netcdf4") as ds_meteo, \
             xr.open_dataset(sat_path, engine="netcdf4") as ds_sat:

            dims_name = ds_meteo["sp"].dims[1:]
            lats_weather = ds_meteo[dims_name[0]].values
            lons_weather = ds_meteo[dims_name[1]].values

            # Crop satellite dataset to ROI
            ds_roi = ds_sat.sel(latitude=slice(lat_min, lat_max),
                                longitude=slice(lon_min, lon_max))
            lats_roi = ds_roi["latitude"].values
            lons_roi = ds_roi["longitude"].values

            # Prepare output dictionary
            data_dict = {
                'lat': lats_roi,
                'lon': lons_roi,
                'PM10': np.full((len(lats_roi), len(lons_roi)), np.nan)
            }

            # --- Loop over ROI pixels ---
            for i, lat in enumerate(lats_roi):
                for j, lon in enumerate(lons_roi):
                    try:
                        ml_input, AOT = self._prepare_ml_input(ds_meteo, ds_roi, lat, lon, config,
                                                               lats_weather, lons_weather)
                        if np.isnan(AOT):
                            continue
                        model = self._load_nearest_model(lat, lon, lats_models, lons_models, models_dir)
                        if model:
                            data_dict['PM10'][i, j] = model.predict(np.array(ml_input).reshape(1, -1))[0]
                        else:
                            self.logger.warning(f"No model found for lat {lat}, lon {lon}")
                    except Exception as e:
                        self.logger.warning(f"Skipping pixel lat {lat}, lon {lon}: {e}")
                        continue

        # --- Save output ---
        self._write_to_netcdf(output_path, data_dict)
        self.logger.info(f"Saved ML inference output to {output_path}")

    # ----------------- Helper Methods -----------------
    @staticmethod
    def _prepare_ml_input(ds_meteo, ds_sat, lat, lon, config, lats_weather, lons_weather):
        ilat = (np.abs(lats_weather - lat)).argmin()
        ilon = (np.abs(lons_weather - lon)).argmin()
        ml_input = []
        AOT = np.nan
        for var_dict in config["variable_order"]:
            if var_dict["data_type"] == "meteo":
                idx = 0
                if var_dict.get("isobaricInhPa") != "None":
                    idx = np.where(ds_meteo["isobaricInhPa"].values == var_dict["isobaricInhPa"])[0][0]
                ml_input.append(ds_meteo[var_dict["var"]][0, idx, ilat, ilon].values.item())
            elif var_dict["data_type"] == "sat":
                AOT = ds_sat[var_dict["var"]].sel(latitude=lat, longitude=lon, method="nearest").values.item()
                ml_input.append(AOT)
        return ml_input, AOT

    @staticmethod
    def _load_nearest_model(lat, lon, lats_models, lons_models, models_dir):
        try:
            ilat, ilon = np.unravel_index(
                np.argmin((lats_models - lat) ** 2 + (lons_models - lon) ** 2),
                lats_models.shape
            )
            path_model = models_dir / f"model_{lats_models[ilat, ilon]}_{lons_models[ilat, ilon]}.pkl"
            if path_model.exists():
                with open(path_model, "rb") as f:
                    return pickle.load(f)
        except Exception:
            # Could be missing CatBoost or invalid pickle
            return None
        return None

    @staticmethod
    def _write_to_netcdf(file_path, data_dict):
        ds_out = xr.Dataset(
            {"PM10": (["lat", "lon"], data_dict['PM10'])},
            coords={"lat": data_dict['lat'], "lon": data_dict['lon']}
        )
        ds_out.to_netcdf(file_path, mode='w', engine="netcdf4")
