<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# Troubleshooting

## The App Cannot Find Map Data

Confirm that map files are available in the maps directory used by the running app. For Docker, prefer a mounted volume so map data persists outside the container.

If map files are missing, use the OSRM map preparation workflow or copy prepared map artifacts into the configured maps directory.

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

## The Streamlit App Does Not Start

Confirm that dependencies are installed in the active Python environment and start the app from the repository root:

```bash
streamlit run app/home.py
```

For Docker runs, confirm that port `8501` is available and mapped:

```bash
docker run -p 8501:8501 calderafleet-image
```
