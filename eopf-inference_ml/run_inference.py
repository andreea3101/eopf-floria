from pathlib import Path
from inference_ml import MLInferenceContainer

container = MLInferenceContainer(
    input_dir="/home/app/data",
    config_dir="/home/app/config",
    output_dir="/home/app/data/out"
)

container.run_product()
