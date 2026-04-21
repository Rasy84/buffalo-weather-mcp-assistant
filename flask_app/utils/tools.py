"""MCP-style dataset tools (aligned with `MCP_DEMO_Buffalo Weather.ipynb`)."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from .data_loader import get_dataframe

_CHARTS_DIR = Path(__file__).resolve().parent.parent / "static" / "charts"


def _apply_chart_style() -> None:
    try:
        plt.style.use("seaborn-v0_8-whitegrid")
    except OSError:
        plt.style.use("ggplot")
    plt.rcParams.update(
        {
            "figure.facecolor": "#1a1d26",
            "axes.facecolor": "#22262f",
            "axes.edgecolor": "#3d4454",
            "axes.labelcolor": "#e8eaed",
            "text.color": "#e8eaed",
            "xtick.color": "#c4c7ce",
            "ytick.color": "#c4c7ce",
            "grid.color": "#3d4454",
            "grid.alpha": 0.6,
            "font.size": 11,
        }
    )


def _unique_chart_path(prefix: str) -> Path:
    _CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    return _CHARTS_DIR / f"{prefix}_{uuid.uuid4().hex[:10]}.png"


def get_total_precipitation() -> float:
    df = get_dataframe()
    return round(float(df["precipitation"].sum()), 2)


def count_rainy_days() -> int:
    df = get_dataframe()
    return int((df["precipitation"] > 0).sum())


def count_snowy_days() -> int:
    df = get_dataframe()
    return int((df["snow"] > 0).sum())


def get_weather_by_date(date: str | pd.Timestamp) -> dict[str, Any] | str:
    df = get_dataframe()
    ts = pd.to_datetime(date, errors="coerce")
    if pd.isna(ts):
        return "No data found for this date (could not parse date)."
    day = ts.normalize()
    mask = df["date"].dt.normalize() == day
    result = df.loc[mask]
    if result.empty:
        return "No data found for this date."
    row = result.iloc[0]
    return {
        "date": row["date"].strftime("%Y-%m-%d"),
        "precipitation": float(row["precipitation"]),
        "snow": float(row["snow"]),
        "latitude": float(row["latitude"]),
        "longitude": float(row["longitude"]),
        "elevation": float(row["elevation"]),
    }


def get_max_precipitation_day() -> dict[str, Any]:
    df = get_dataframe()
    row = df.loc[df["precipitation"].idxmax()]
    return {
        "date": row["date"].strftime("%Y-%m-%d"),
        "precipitation": float(row["precipitation"]),
    }


def get_date_range() -> dict[str, str]:
    df = get_dataframe()
    return {
        "start_date": df["date"].min().strftime("%Y-%m-%d"),
        "end_date": df["date"].max().strftime("%Y-%m-%d"),
    }


def count_no_rain_days() -> int:
    df = get_dataframe()
    return int((df["precipitation"] == 0).sum())


def count_no_snow_days() -> int:
    df = get_dataframe()
    return int((df["snow"] == 0).sum())


def get_total_snow() -> float:
    df = get_dataframe()
    return round(float(df["snow"].sum()), 2)


def get_station_info() -> dict[str, Any]:
    """Single-station coordinates from the cleaned file (same on every row)."""
    df = get_dataframe()
    row = df.iloc[0]
    return {
        "latitude": float(row["latitude"]),
        "longitude": float(row["longitude"]),
        "elevation_ft": float(row["elevation"]),
        "station_name": "Buffalo 1.3 NW, NY (US1NYER0024)",
        "station_id": "US1NYER0024",
    }


def plot_precipitation_trend() -> str:
    """Save chart to static/charts; return URL path for Flask static."""
    df = get_dataframe()
    _apply_chart_style()
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(df["date"], df["precipitation"], color="#38bdf8", linewidth=2.2, marker="o", markersize=5)
    ax.set_title("Precipitation trend over time", fontsize=15, fontweight="bold", color="#f8fafc", pad=14)
    ax.set_xlabel("Date", fontsize=12)
    ax.set_ylabel("Precipitation (inches)", fontsize=12)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    fig.autofmt_xdate(rotation=40)
    ax.set_ylim(bottom=0)
    plt.tight_layout()
    path = _unique_chart_path("precip_trend")
    fig.savefig(path, dpi=140, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return f"/static/charts/{path.name}"


def plot_snow_trend() -> str:
    df = get_dataframe()
    _apply_chart_style()
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(df["date"], df["snow"], color="#a78bfa", linewidth=2.2, marker="o", markersize=5)
    ax.set_title("Snow trend over time", fontsize=15, fontweight="bold", color="#f8fafc", pad=14)
    ax.set_xlabel("Date", fontsize=12)
    ax.set_ylabel("Snow (inches)", fontsize=12)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    fig.autofmt_xdate(rotation=40)
    ax.set_ylim(bottom=0)
    plt.tight_layout()
    path = _unique_chart_path("snow_trend")
    fig.savefig(path, dpi=140, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return f"/static/charts/{path.name}"


def plot_rainy_vs_non_rainy() -> str:
    df = get_dataframe()
    _apply_chart_style()
    rainy = (df["precipitation"] > 0).sum()
    dry = (df["precipitation"] == 0).sum()
    labels = ["No rain", "Rain"]
    values = [dry, rainy]
    colors = ["#64748b", "#22d3ee"]
    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(labels, values, color=colors, edgecolor="#334155", linewidth=1.2)
    ax.set_title("Rainy vs non-rainy days", fontsize=15, fontweight="bold", color="#f8fafc", pad=14)
    ax.set_ylabel("Day count", fontsize=12)
    for bar, v in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3, str(int(v)), ha="center", va="bottom", fontsize=12, color="#e8eaed")
    plt.tight_layout()
    path = _unique_chart_path("rain_vs_dry")
    fig.savefig(path, dpi=140, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return f"/static/charts/{path.name}"


def plot_snowy_vs_non_snowy() -> str:
    df = get_dataframe()
    _apply_chart_style()
    snowy = (df["snow"] > 0).sum()
    no_snow = (df["snow"] == 0).sum()
    labels = ["No snow", "Snow"]
    values = [no_snow, snowy]
    colors = ["#94a3b8", "#c084fc"]
    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(labels, values, color=colors, edgecolor="#334155", linewidth=1.2)
    ax.set_title("Snowy vs non-snowy days", fontsize=15, fontweight="bold", color="#f8fafc", pad=14)
    ax.set_ylabel("Day count", fontsize=12)
    for bar, v in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3, str(int(v)), ha="center", va="bottom", fontsize=12, color="#e8eaed")
    plt.tight_layout()
    path = _unique_chart_path("snow_vs_none")
    fig.savefig(path, dpi=140, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return f"/static/charts/{path.name}"
