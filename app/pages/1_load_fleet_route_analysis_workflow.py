# Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

from pathlib import Path
import sys
import importlib


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

MODULE_NAME = "app.workflows.load_fleet_route_viability_analysis.page"

# Streamlit page execution can leave a stale module object behind; a fresh import
# is more reliable here than reloading the existing entry.
sys.modules.pop(MODULE_NAME, None)
importlib.import_module(MODULE_NAME)
