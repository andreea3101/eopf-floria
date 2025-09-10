# Base: slim Python with EOPF installed
FROM python:3.11-slim

# # Install system deps if needed (example: libgdal, proj, etc. if your processors need them)
# RUN apt-get update && apt-get install -y \
#     libgdal-dev \
#     && rm -rf /var/lib/apt/lists/*

# Install EOPF-CPM (and extras if you use Dask/cluster plugins)
RUN pip install --no-cache-dir eopf[cluster-plugin]

# Default workdir
WORKDIR /app
