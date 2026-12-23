<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# Troubleshooting

## The Image Does Not Download

The image is public, so no sign-in is needed. If `docker pull ghcr.io/idaholab/calderafleet:latest` fails:

- Make sure Docker Desktop is open and running.
- Check the image name for typos. It must be all lowercase.
- If you are on a company network, a proxy or firewall may block `ghcr.io`. Try another network or ask your IT team.

## The App Does Not Start or the Page Does Not Load

- Make sure the `docker run` command includes `-p 8501:8501`, and open `http://localhost:8501`.
- If Docker reports that the port is already allocated, another copy of CalderaFleet (or another program) is using port 8501. Stop the other copy with `docker stop calderafleet`, or list running containers with `docker ps` and stop the one using port 8501.
- If Docker reports that the name `calderafleet` is already in use, an old container with that name exists. Remove it with `docker rm -f calderafleet` and run the command again.
- On Apple silicon Macs, add `--platform linux/amd64` after `docker run`.

## The App Cannot Find Map Data

If the app shows "'maps_dir' not found", CalderaFleet was started without your maps folder. Start it again with the `--mount` option shown in [Getting Started](getting-started.md#4-start-calderafleet). The `target` part must be exactly `/app/CalderaFleet/mounted_maps_data_directory`.

If the folder is mounted but the route analysis workflow cannot find a map, use the [OSRM map preparation workflow](workflows/osrm-map-preparation.md) to prepare the region your routes are in, or copy previously prepared map files into your maps folder.

On Windows, if the maps folder path contains spaces, keep the whole `--mount` value inside double quotes as shown in Getting Started.

## Workbook Validation Fails

Check the validation message first. The most common causes are:

| Problem | Fix |
| --- | --- |
| Missing sheet | Add the required sheet using the exact expected name. |
| Sheets are out of order | Reorder sheets to match the workflow requirements. |
| Missing column | Add the required column using the exact expected name. |
| Blank required values | Fill every required value. |
| Non-numeric values | Replace text values in numeric columns with numbers. |
| Unknown IDs | Make sure referenced vehicles, chargers, and locations exist in their defining sheets. |

## The Docs Build Fails

Install the docs tooling and run the strict build from the repository root:

```bash
python -m pip install --upgrade pip
python -m pip install --group docs
python -m mkdocs build --strict
```

If the build reports a missing page, check `mkdocs.yml` and confirm the file exists under `docs/`.

## Map Processing Fails or the Container Stops

Processing a large map can need more memory than Docker allows by default. See [Option to increase docker container memory](workflows/osrm-map-preparation.md#option-to-increase-docker-container-memory), or prepare a smaller region.
