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

## Documentation

Install the documentation tooling:

```
python -m pip install --upgrade pip
python -m pip install --group docs
```

Preview the user guide locally:

```
python -m mkdocs serve
```

Build the static documentation site:

```
python -m mkdocs build --strict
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
docker exec -it <container_id_or_name> /bin/bash
```
## Build and Run CalderaFleet
```
docker build -t calderafleet-image -f docker/Dockerfile .
docker run -p 8501:8501 calderafleet-image
```

## Legacy Docker Build

The previous Docker build is retained for troubleshooting and should not be used for new installs.

```
docker build -t calderafleet-image-legacy -f docker/Dockerfile_legacy .
```


## Open browser

```
http://localhost:8501
```
