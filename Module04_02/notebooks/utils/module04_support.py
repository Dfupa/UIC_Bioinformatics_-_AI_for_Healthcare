"""Small shared path/version utilities.
"""

from importlib.metadata import version
from pathlib import Path
import platform
import sys


def find_project_root(start, marker="Module04_02/data/S01_clinical_fragments.jsonl"):
    """Return a parent containing marker, or raise with the searched start path."""
    start = Path(start).resolve()
    for candidate in (start, *start.parents):
        if (candidate / marker).is_file():
            return candidate
    raise FileNotFoundError(f"Cannot find {marker} from {start}. Check the approved input root.")


def require_files(root, relative_paths):
    """Return resolved paths in input order. Missing input raises and nothing is created."""
    paths = []
    for relative_path in relative_paths:
        path = Path(root) / relative_path
        if not path.is_file():
            raise FileNotFoundError(f"Required course file missing: {path}")
        paths.append(path)
    return paths


def runtime_versions(packages=("pandas", "spacy")):
    """Return actual Python/platform/package versions."""
    result = {"python": sys.version.split()[0], "platform": platform.platform()}
    for package in packages:
        result[package] = version(package)
    return result
