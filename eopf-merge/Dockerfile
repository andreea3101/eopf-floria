# -------------------------
# Base image: EOPF CPM
# -------------------------
FROM registry.eopf.copernicus.eu/cpm/eopf-cpm:latest

# -------------------------
# Working directory inside container
# -------------------------
WORKDIR /home/app

# -------------------------
# Copy project files
# -------------------------
# Copy scripts
COPY merge.py run_merge.py ./

# -------------------------
# Entry point
# -------------------------
ENTRYPOINT ["python", "merge.py"]
