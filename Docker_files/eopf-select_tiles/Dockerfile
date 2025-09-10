FROM registry.eopf.copernicus.eu/cpm/eopf-cpm:latest

WORKDIR /home/app

# Copy your code
COPY run_select_tiles.py .
COPY eopf_select_tiles ./eopf_select_tiles
COPY config ./config

CMD ["python", "run_select_tiles.py"]
