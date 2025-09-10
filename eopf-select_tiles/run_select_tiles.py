from pathlib import Path
from eopf_select_tiles.product.eo_container import SelectTilesContainer

def main():
    # Define input and output directories
    input_dir = Path("/home/app/config")   # Must contain config_zone.nc
    output_dir = Path("/home/app/output")  # Will store zones.txt and nb_zones.txt
    output_dir.mkdir(parents=True, exist_ok=True)

    # Instantiate the container
    container = SelectTilesContainer(name="select_tiles_container")

    # Manually set CPM attributes normally provided by CPM runtime
    container.input_dir = input_dir
    container.output_dir = output_dir

    # Run the product
    container.run_product()

    print(f"Processing complete. Results are in {output_dir}")

if __name__ == "__main__":
    main()
