# CalderaFleet

## Environment Setup

```
conda create -n streamlit python=3.13
conda activate streamlit
pip install streamlit
pip install openpyxl
```

## Environment Testing

```
streamlit hello
```

## Basic Streamlit concepts

Run your app
```
streamlit run your_script.py [-- script args]
```

## Build the Docker Container

The command needs to be run from CalderaFleet dir.
```
docker build -t calderafleet-image -f docker/Dockerfile .
```

## Shell into Docker container

```
docker run -it --rm calderafleet-image /bin/bash
```

## Shell into already running Docker container

```
docker ps
docker exec -it calderafleet-image /bin/bash
```
## Build and Run Streamlit app
```
docker build -t calderafleet-image -f docker/Dockerfile .
docker run -p 8501:8501 calderafleet-image
```

## Build and Run Streamlit app for Caldera_CDM with osrm-backend
```
docker build -t calderafleet-image-cdm-osrm -f docker/Dockerfile_CDM_osrm .
docker run -p 8501:8501 calderafleet-image-cdm-osrm
```


## Open browser

```
http://localhost:8501
```