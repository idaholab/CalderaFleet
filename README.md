<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# CalderaFleet

CalderaFleet is a browser-based tool for evaluating and optimizing fleet electrification plans. Built on the Caldera EV modeling toolkit, it assesses route feasibility, sizes charging infrastructure, estimates charging load profiles and operating costs, and models managed charging and on-site battery storage to reduce peak demand.

## Getting Started

CalderaFleet runs in Docker and is published as a ready-to-run image. No build or sign-in is needed.

1. Install and open [Docker Desktop](https://docs.docker.com/get-started/introduction/get-docker-desktop/).
2. Create an empty folder for map data, for example `C:\Users\USER_NAME\Documents\calderafleet-maps` on Windows or `~/Documents/calderafleet-maps` on macOS and Linux.
3. Download the image:

   ```
   docker pull ghcr.io/idaholab/calderafleet:latest
   ```

4. Start CalderaFleet, using your maps folder as `source`:

   Windows (PowerShell):

   ```
   docker run --rm --name calderafleet -p 8501:8501 --mount "type=bind,source=C:\Users\USER_NAME\Documents\calderafleet-maps,target=/app/CalderaFleet/mounted_maps_data_directory" ghcr.io/idaholab/calderafleet:latest
   ```

   macOS and Linux:

   ```
   docker run --rm --name calderafleet -p 8501:8501 --mount "type=bind,source=$HOME/Documents/calderafleet-maps,target=/app/CalderaFleet/mounted_maps_data_directory" ghcr.io/idaholab/calderafleet:latest
   ```

   On Apple silicon Macs, add `--platform linux/amd64` after `docker run`.

5. Open http://localhost:8501 in a browser. To stop CalderaFleet, press `Ctrl+C` or run `docker stop calderafleet`.

The maps folder keeps the OpenStreetMap routing data used by the fleet route analysis workflow, so maps only need to be downloaded once. To update to the newest release, run `docker pull ghcr.io/idaholab/calderafleet:latest` again.

See [Getting Started](https://idaholab.github.io/CalderaFleet/getting-started/) in the user guide for system requirements, specific versions, and map preparation, and [Troubleshooting](https://idaholab.github.io/CalderaFleet/troubleshooting/) if something does not work.

## Documentation

The user guide is published at https://idaholab.github.io/CalderaFleet/.

Its source is in the [docs](docs/) folder and is built with MkDocs. To preview it locally while editing:

```
python -m pip install --upgrade pip
python -m pip install --group docs
python -m mkdocs serve
```

To build the static site, run `python -m mkdocs build --strict`.

## Building from Source

Building the image from source currently requires INL-internal resources (the CalderaBESS dependency and the INL network), so most users should use the published image. See [Building from Source](https://idaholab.github.io/CalderaFleet/getting-started/#building-from-source).

## License

Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

CalderaFleet is licensed under the Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE.txt](NOTICE.txt).

## Acknowledgements

Portions of this software were developed with the assistance of AI coding tools (Claude, by Anthropic). All AI-assisted changes were reviewed by the CalderaFleet developers.
