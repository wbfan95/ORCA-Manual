"""Shared paths and constants for ORCA 7.0 manual upstream sync and build tools."""

from pathlib import Path

DEFAULT_BASE_URL = "https://www.faccts.de/docs/orca/7.0/manual/"

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_DIR = ROOT / "upstream"
DOCS_SOURCE_DIR = ROOT / "docs" / "source"
DOCS_BUILD_DIR = ROOT / "docs" / "_build"
MANIFEST_PATH = ROOT / "upstream_manifest.json"
FETCH_STATE_PATH = UPSTREAM_DIR / "fetch_state.json"

SKIP_SOURCE_DOCS = {"genindex.md", "html_versions.md"}

STATIC_ASSET_PATHS = [
    "_static/orca.svg",
    "_static/css/custom.css",
    "_static/documentation_options.js",
]

PDF_ASSET_PATH = "_static/pdf/orca.pdf"

HAND_MAINTAINED_SOURCE_FILES = {
    "conf.py",
    "_static/css/custom.css",
    "_static/js/sw_cleanup.js",
}
