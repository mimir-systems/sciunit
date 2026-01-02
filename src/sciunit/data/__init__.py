"""Unit definition data files."""

from pathlib import Path

DATA_DIR = Path(__file__).parent


def get_data_path(filename: str) -> Path:
    """Get the path to a data file."""
    return DATA_DIR / filename
