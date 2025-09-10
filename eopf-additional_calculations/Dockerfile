# ------------------------------
# Base image: EOPF CPM
# ------------------------------
FROM registry.eopf.copernicus.eu/cpm/eopf-cpm:latest

# ------------------------------
# Set working directory
# ------------------------------
WORKDIR /home/app


# ------------------------------
# Copy container code and config
# ------------------------------
COPY eo_container.py ./
COPY run_additional_calculations.py ./
COPY config ./config
COPY data ./data

# Ensure directories exist for input/output
RUN mkdir -p /home/app/data/weather /home/app/data/sat /home/app/data/out

# ------------------------------
# Entrypoint
# ------------------------------
ENTRYPOINT ["python", "run_additional_calculations.py"]
