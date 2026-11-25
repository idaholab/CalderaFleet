<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# CalderaFleet

CalderaFleet is a browser-based tool for evaluating and optimizing fleet electrification plans. Built on the Caldera EV modeling toolkit, it assesses route feasibility, sizes charging infrastructure, estimates charging load profiles and operating costs, and models managed charging and on-site battery storage to reduce peak demand.

## Getting Started

CalderaFleet runs in Docker. Install [Docker Desktop](https://docs.docker.com/get-started/introduction/get-docker-desktop/), then build and run the image from the repository root:

```
git submodule update --init --recursive
docker build -t calderafleet-image -f docker/Dockerfile .
docker run -p 8501:8501 --mount type=bind,source=/path/to/maps/directory,target=/app/CalderaFleet/mounted_maps_data_directory calderafleet-image
```

Then open http://localhost:8501 in a browser.

The mounted maps directory holds the OpenStreetMap routing data used by the fleet route analysis workflow, so it persists between runs. See the user guide for how to download and prepare maps and for the input file formats.

## Documentation

The user guide is built with MkDocs.

```
python -m pip install --upgrade pip
python -m pip install --group docs
python -m mkdocs serve
```

To build the static site, run `python -m mkdocs build --strict`.

## License

Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

CalderaFleet is licensed under the Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE.txt](NOTICE.txt).

## Acknowledgements

Portions of this software were developed with the assistance of AI coding tools (Claude, by Anthropic). All AI-assisted changes were reviewed by the CalderaFleet developers.
