"""The handling of paths is the responsibility of this file."""

import os
import sys
from pathlib import Path


def resource_path(relative_path: str, write=False) -> Path:
    """Get absolute path to a resource, handling PyInstaller bundling.

    When the app is frozen (PyInstaller), `write=True` redirects to user
    AppData/Alpha (for writable files), while `write=False` points inside
    the frozen executable's temporary directory (read‑only assets).

    Args:
        relative_path: Path relative to the project root or bundle.
        write: Whether the path is for writing. If True, the parent directory
               is created automatically.

    Returns:
        Absolute Path object pointing to the resource.
    """
    if getattr(sys, "frozen", False):
        if write:
            base = Path(os.environ.get("APPDATA", Path.home())) / "Alpha"
        else:
            base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).parent.parent.parent

    target = base / relative_path
    if write:
        target.parent.mkdir(parents=True, exist_ok=True)
    return target
