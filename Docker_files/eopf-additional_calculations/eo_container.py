from pathlib import Path
from eopf.product import EOContainer
import xarray as xr
import numpy as np
import json

class AdditionalCalculationsContainer(EOContainer):
    """CPM container for additional calculations on weather and satellite data."""

    def __init__(self, name="additional_calculations", **kwargs):
        super().__init__(name=name, **kwargs)

    def run_product(self):
        # CPM will provide input/output directories
        weather_file = Path(self.input_dir) / "weather" / "MERGE_box.nc"
        sat_file = Path(self.input_dir) / "sat" / "2025-09-07_0.05.nc"
        config_file = Path(self.config_dir) / "conf-process.json"
        output_weather = Path(self.output_dir) / "AIRD_weather.nc"
        output_sat = Path(self.output_dir) / "AIRD_sat.nc"

        # Load processing config
        with open(config_file, "r") as f:
            config = json.load(f)

        with xr.open_dataset(weather_file) as ds_meteo, xr.open_dataset(sat_file) as ds_sat:
            for function in config.get("function_order", []):
                if function == "rename_by_short_name":
                    ds_meteo = self.rename_by_short_name(ds_meteo)
                    ds_sat = self.rename_by_short_name(ds_sat)
                elif function == "add_sreh":
                    ds_meteo = self.add_sreh(ds_meteo)
                elif function == "add_angstrom":
                    ds_sat = self.add_angstrom(ds_sat)
                elif function == "add_10si":
                    ds_meteo = self.add_10si(ds_meteo)
                elif function == "remove_10u":
                    ds_meteo = ds_meteo.drop_vars(["10u"])
                elif function == "remove_10v":
                    ds_meteo = ds_meteo.drop_vars(["10v"])
                elif function == "add_blh":
                    ds_meteo = self.add_blh(ds_meteo)
                elif function == "add_pt":
                    ds_meteo = self.add_pt(ds_meteo)

            # Save outputs
            ds_meteo.to_netcdf(output_weather, "w")
            ds_sat.to_netcdf(output_sat, "w")

    # ------------------- Helper Methods -------------------

    @staticmethod
    def rename_by_short_name(ds):
        for var in ds.variables:
            if "GRIB_shortName" in ds[var].attrs:
                ds = ds.rename({var: ds[var].GRIB_shortName})
        return ds

    @staticmethod
    def add_pt(ds_meteo):
        R_over_cp = 2.0 / 7.0
        P0 = 1000
        dims = ds_meteo["t"].dims
        pt = ds_meteo["t"][0, :] * np.power(P0 / ds_meteo["isobaricInhPa"][:], R_over_cp)
        ds_meteo["pt"] = (dims, [pt])
        return ds_meteo

    @staticmethod
    def add_blh(ds_meteo):
        nb_levels = len(ds_meteo["isobaricInhPa"])
        dims = ds_meteo["u"].dims
        blh = np.full(np.shape(ds_meteo["u"])[2:], np.nan)
        theta_surf = ds_meteo["pt"][0][-1, :, :]
        g = 9.80665

        for level in range(nb_levels - 1, -1, -1):
            theta_z = ds_meteo["pt"][0][level, :, :]
            U_z = ds_meteo["u"][0][level, :, :]
            V_z = ds_meteo["v"][0][level, :, :]
            geopot_z = ds_meteo["z"][0][level, :, :]
            Rib = geopot_z * (theta_z - theta_surf) / ((theta_z + theta_surf) / 2 * (U_z ** 2 + V_z ** 2))
            blh = np.where(np.isnan(blh) & (Rib >= 0.3), geopot_z / g, blh)

        blh_dims = dims[:1] + ("surface",) + dims[2:]
        ds_meteo["blh"] = (blh_dims, [[blh]])
        return ds_meteo

    @staticmethod
    def add_sreh(ds_meteo):
        t = ds_meteo["t2m"] - 273.15
        d = ds_meteo["d2m"] - 273.15
        c, b = 243.03, 17.625
        top = c * b * (d - t)
        bottom = (243.04 + t) * (243.03 + d)
        hu = np.exp(top / bottom)
        ds_meteo["sreh"] = hu * 100
        return ds_meteo

    @staticmethod
    def add_angstrom(ds_sat):
        # TODO: implement actual AOT calculation if variables exist
        return ds_sat

    @staticmethod
    def add_10si(ds_meteo):
        si_data = np.sqrt(ds_meteo["10u"] ** 2 + ds_meteo["10v"] ** 2)
        ds_meteo["10si"] = si_data
        return ds_meteo
