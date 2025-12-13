FROM python:3.12-slim

WORKDIR /app

# installing the suitble tools
RUN apt-get update && apt-get install -y libjpeg-dev zlib1g-dev && rm -rf /var/lib/apt/lists/*

# copying and insall the python needed tools 
COPY requirements.txt .

# for controlling usage of pictures
RUN pip install --no-cache-dir -r requirements.txt

# copy all code project
COPY api.py worker.py /app/

# creating the upload directory
RUN mkdir uploads

# useful port
EXPOSE 8000
