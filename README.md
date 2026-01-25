# CalderaFleet

## Environment Setup

```
conda create -n streamlit python=3.13
conda activate streamlit
pip install streamlit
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