# -------------------------
# Base image: EOPF CPM
# -------------------------
FROM registry.eopf.copernicus.eu/cpm/eopf-cpm:latest

# -------------------------
# Working directory inside container
# -------------------------
WORKDIR /home/app

RUN pip install catboost


# -------------------------
# Copy project files
# -------------------------
# Copy scripts
COPY inference_ml.py run_inference.py ./

# Copy configuration
# COPY config ./config

# Copy data folder structure (optional; large files can be mounted)
# COPY data ./data

# -------------------------
# Entry point
# -------------------------
# CPM usually calls the container via run_inference.py
ENTRYPOINT ["python", "run_inference.py"]
