# 1. Base image 3.8.10-slim
FROM python:3.8.10-slim

# sets the working directory for the container : all commands will be run from this directory
WORKDIR /home/app

# Copy the requirements.txt file to the home directory of the app user
COPY ./requirements.txt ./installation/requirements.txt

# 3. Install dependencies
RUN pip install -r ./installation/requirements.txt

# Copy the python script to the home directory of the app user
COPY ./app . 

# sets the entrypoint for the container : this is the command that will be run when the container starts
# in this case, we run the python script
ENTRYPOINT ["python", "select_tiles.py"]
# Arguments needed : python additionnal_calculations weather_file sat_file config_file output_meteo output_sat

