from pathlib import Path
import xarray as xr
from eopf.product import EOContainer, EOProduct

class MergeContainer(EOContainer):
    """CPM container to merge multiple ML-inferred NetCDF outputs."""

    def __init__(self, name="merge_container", input_dir=None, output_dir=None, **kwargs):
        super().__init__(name=name, **kwargs)
        self.input_dir = Path(input_dir) if input_dir else Path("/home/app/data")
        self.output_dir = Path(output_dir) if output_dir else Path("/home/app/data/out")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Ensure logger exists
        if not hasattr(self, "logger"):
            import logging
            self.logger = logging.getLogger(self.name)
            logging.basicConfig(level=logging.INFO)

    def run_product(self, infered_file_list, output_filename="final_pm10.nc"):
        # Load datasets directly from file paths
        datasets = [xr.open_dataset(f, engine="netcdf4") for f in infered_file_list]

        # Merge datasets
        merged_ds = xr.merge(datasets)

        # Save output as EOProduct
        out_product_path = self.output_dir / output_filename
        merged_ds.to_netcdf(out_product_path, mode='w')

        out_product = EOProduct(name="final_pm10", path=str(out_product_path))
        out_product.metadata = {
            "source_files": infered_file_list,
            "method": "ML-inference merge",
            "description": "Merged PM10 outputs from multiple zones"
        }

        self.logger.info(f"Merged {len(infered_file_list)} datasets into {out_product.path}")
        return out_product



if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Merge multiple ML-inferred NetCDF files into one.")
    parser.add_argument("--infered_file_list", type=str, required=True,
                        help="Comma-separated list of NetCDF files to merge")
    parser.add_argument("--output_file", type=str, default="final_pm10.nc",
                        help="Name of the output NetCDF file")
    args = parser.parse_args()

    files = [f.strip() for f in args.infered_file_list.split(",")]
    container = MergeContainer()
    container.run_product(files, args.output_file)
