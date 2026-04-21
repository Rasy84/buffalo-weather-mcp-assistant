"""Load and cache the cleaned Buffalo weather CSV."""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

_DATAFRAME: pd.DataFrame | None = None


def _default_csv_path() -> Path:
    """
    Prefer `flask_app/data/Buffalo_Weather_Cleaned.csv` (clone-friendly);
    fall back to CSV beside the MCP project folder.
    """
    base = Path(__file__).resolve().parent.parent
    bundled = base / "data" / "Buffalo_Weather_Cleaned.csv"
    if bundled.is_file():
        return bundled
    return base.parent / "Buffalo_Weather_Cleaned.csv"


def load_dataset(csv_path: str | os.PathLike[str] | None = None) -> pd.DataFrame:
    """
    Load the cleaned dataset, parse dates, and return a sorted dataframe.

    Columns: latitude, longitude, elevation, date, precipitation, snow
    """
    global _DATAFRAME
    path = Path(csv_path) if csv_path else _default_csv_path()
    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {path}")

    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)
    _DATAFRAME = df
    return df


def get_dataframe() -> pd.DataFrame:
    """Return cached dataframe; load default CSV if needed."""
    global _DATAFRAME
    if _DATAFRAME is None:
        load_dataset()
    assert _DATAFRAME is not None
    return _DATAFRAME.copy()
