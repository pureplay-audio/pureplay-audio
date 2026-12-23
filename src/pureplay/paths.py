"""Dónde guarda PurePlay Audio sus datos. Nunca junto al programa, que puede ser de solo lectura."""

import os
import sys
from pathlib import Path


def data_dir() -> Path:
    if custom := os.environ.get("PUREPLAY_DATA"):
        return Path(custom)
    if sys.platform == "win32":
        return Path(os.environ["LOCALAPPDATA"]) / "PurePlay"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "PurePlay"
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / "PurePlay"


def models_dir() -> Path:
    return data_dir() / "models"


def library_dir() -> Path:
    return data_dir() / "biblioteca"
