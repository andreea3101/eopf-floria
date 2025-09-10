from pathlib import Path
from eo_container import AdditionalCalculationsContainer

container = AdditionalCalculationsContainer()
container.input_dir = Path("/home/app/data")
container.output_dir = Path("/home/app/data/out")
container.config_dir = Path("/home/app/config")
container.run_product()
