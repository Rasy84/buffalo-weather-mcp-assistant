"""Smart routing: natural language → MCP-style tool (matches notebook `simulate_mcp_query_smart`)."""

from __future__ import annotations

import re
from typing import Any

from . import tools


def _fmt_text(tool: str | None, lines: list[str]) -> str:
    body = "\n".join(lines)
    if tool:
        return f"[Tool: {tool}]\n\n{body}"
    return body


def _help_message() -> str:
    return _fmt_text(
        "help",
        [
            "**You can ask in your own words.** Here are ideas:",
            "",
            "**Numbers:** total precipitation / total snow, rainy or snowy **day counts**, days with **no rain** or **no snow**.",
            "**Lookups:** **weather on YYYY-MM-DD**, **date range**, **highest precipitation** day.",
            "**Charts:** “precipitation trend”, “snow trend”, “rainy vs non-rainy”, “snowy vs non-snowy” (also try “**show rain chart**”, “**show snow day**”).",
            "**Map:** “**where is the station**”, “**coordinates**”, or check the **map** in the sidebar — same lat/lon as in the CSV.",
            "",
            "Type **help** any time to see this list.",
        ],
    )


def route_user_query(user_query: str) -> dict[str, Any]:
    """
    Route a user message to the correct tool.

    Returns a dict with keys: ok, kind ('text'|'chart'|'error'), tool, message, chart_url (optional).
    """
    raw = user_query.strip()
    query = re.sub(r"\s+", " ", raw.lower())

    tool: str | None = None
    chart_url: str | None = None

    if not raw:
        return {
            "ok": False,
            "kind": "error",
            "tool": None,
            "message": "Please enter a question about the Buffalo weather dataset.",
            "chart_url": None,
        }

    # --- Help ---
    if (
        query in ("help", "?", "examples")
        or query.startswith("what can you do")
        or query.startswith("what do you do")
        or "what can i ask" in query
        or "what to ask" in query
        or "list questions" in query
        or query == "show me what i can ask"
    ):
        return {"ok": True, "kind": "text", "tool": "help", "message": _help_message(), "chart_url": None}

    # --- Text: total precipitation ---
    if (
        "total precipitation" in query
        or "total rain" in query
        or "overall precipitation" in query
        or re.search(r"\btotal\s+precipitation\b", query)
        or (query.startswith("what is the total") and "precip" in query)
    ):
        tool = "get_total_precipitation()"
        val = tools.get_total_precipitation()
        msg = _fmt_text(
            tool,
            [
                f"The total recorded precipitation across the dataset is **{val} inches**.",
                "_All values come from the cleaned Buffalo station CSV._",
            ],
        )
        return {"ok": True, "kind": "text", "tool": tool, "message": msg, "chart_url": None}

    # --- Text: total snow ---
    if (
        "total snow" in query
        or "sum of snow" in query
        or "snowfall total" in query
        or (query.startswith("how much snow") and "total" in query)
    ):
        tool = "get_total_snow()"
        val = tools.get_total_snow()
        msg = _fmt_text(
            tool,
            [f"The **total recorded snowfall** across the dataset is **{val} inches**."],
        )
        return {"ok": True, "kind": "text", "tool": tool, "message": msg, "chart_url": None}

    # --- Text: rainy days ---
    if (
        "rainy days" in query
        or "rain days" in query
        or "how many rain" in query
        or "count rainy" in query
        or "days with rain" in query
    ):
        tool = "count_rainy_days()"
        val = tools.count_rainy_days()
        msg = _fmt_text(tool, [f"There are **{val}** days with precipitation greater than zero (rainy days)."])
        return {"ok": True, "kind": "text", "tool": tool, "message": msg, "chart_url": None}

    # --- Text: snowy days ---
    if (
        "snowy days" in query
        or "snow days" in query
        or "how many snow" in query
        or "count snowy" in query
        or "days with snow" in query
    ):
        tool = "count_snowy_days()"
        val = tools.count_snowy_days()
        msg = _fmt_text(tool, [f"There are **{val}** days with snow greater than zero (snowy days)."])
        return {"ok": True, "kind": "text", "tool": tool, "message": msg, "chart_url": None}

    # --- Text: no rain / no snow ---
    if (
        "no rain" in query
        or "without rain" in query
        or "days had no rain" in query
        or "zero precipitation" in query
        or "no precipitation" in query
    ):
        tool = "count_no_rain_days()"
        val = tools.count_no_rain_days()
        msg = _fmt_text(
            tool,
            [f"There are **{val}** days where precipitation is exactly 0 (no rain in the measurements)."],
        )
        return {"ok": True, "kind": "text", "tool": tool, "message": msg, "chart_url": None}

    if "no snow" in query or "without snow" in query or "days had no snow" in query:
        tool = "count_no_snow_days()"
        val = tools.count_no_snow_days()
        msg = _fmt_text(tool, [f"There are **{val}** days with no snow recorded (snow amount is 0)."])
        return {"ok": True, "kind": "text", "tool": tool, "message": msg, "chart_url": None}

    # --- Text: max precipitation ---
    if (
        "highest precipitation" in query
        or "maximum precipitation" in query
        or "most rain" in query
        or "heaviest rain" in query
        or "max precipitation" in query
    ):
        tool = "get_max_precipitation_day()"
        info = tools.get_max_precipitation_day()
        msg = _fmt_text(
            tool,
            [
                f"The highest daily precipitation was **{info['precipitation']} inches** on **{info['date']}**.",
            ],
        )
        return {"ok": True, "kind": "text", "tool": tool, "message": msg, "chart_url": None}

    # --- Text: date range ---
    if (
        "date range" in query
        or "data range" in query
        or "start and end date" in query
        or ("range" in query and "dataset" in query)
    ):
        tool = "get_date_range()"
        r = tools.get_date_range()
        msg = _fmt_text(
            tool,
            [f"The dataset spans **{r['start_date']}** through **{r['end_date']}** (inclusive of available rows)."],
        )
        return {"ok": True, "kind": "text", "tool": tool, "message": msg, "chart_url": None}

    # --- Weather on date ---
    if "weather on" in query or "weather for" in query:
        try:
            if "weather on" in query:
                date_part = raw.split("weather on")[-1].strip()
            else:
                date_part = raw.split("weather for")[-1].strip()
            date_part = re.split(r"[.?!\n]", date_part)[0].strip()
            tool = f'get_weather_by_date("{date_part}")'
            result = tools.get_weather_by_date(date_part)
            if isinstance(result, str):
                msg = _fmt_text(tool, [result])
            else:
                msg = _fmt_text(
                    tool,
                    [
                        f"**Date:** {result['date']}",
                        f"**Precipitation:** {result['precipitation']} in",
                        f"**Snow:** {result['snow']} in",
                        f"**Location:** {result['latitude']:.5f}, {result['longitude']:.5f} (elevation {result['elevation']} ft)",
                    ],
                )
            return {"ok": True, "kind": "text", "tool": tool, "message": msg, "chart_url": None}
        except Exception:
            return {
                "ok": False,
                "kind": "error",
                "tool": None,
                "message": _fmt_text(None, ["Could not understand the date. Try a format like **2026-03-10**."]),
                "chart_url": None,
            }

    # --- Charts ---
    if (
        "show precipitation trend" in query
        or "precipitation trend" in query
        or "plot precipitation trend" in query
        or "precipitation over time" in query
        or "rainfall trend" in query
        or "visualize precipitation" in query
        or "show rain chart" in query
        or "rain chart" in query
        or "graph of rain" in query
        or "graph of precipitation" in query
        or "rain over time" in query
    ):
        tool = "plot_precipitation_trend()"
        chart_url = tools.plot_precipitation_trend()
        msg = _fmt_text(tool, ["Generated **precipitation trend** chart from the dataset."])
        return {"ok": True, "kind": "chart", "tool": tool, "message": msg, "chart_url": chart_url}

    if (
        "show snow trend" in query
        or "snow trend" in query
        or "plot snow trend" in query
        or "snow over time" in query
        or "visualize snow" in query
        or "snowfall trend" in query
        or "snow graph" in query
        or "snowfall over time" in query
    ):
        tool = "plot_snow_trend()"
        chart_url = tools.plot_snow_trend()
        msg = _fmt_text(tool, ["Generated **snow trend** chart from the dataset."])
        return {"ok": True, "kind": "chart", "tool": tool, "message": msg, "chart_url": chart_url}

    if (
        "show rainy vs non-rainy" in query
        or "rainy vs non-rainy" in query
        or "rain distribution" in query
        or "rainy versus" in query
        or "show rainy day" in query
        or "show rain day" in query
        or "rainy day chart" in query
        or "rainy days chart" in query
        or "chart rainy" in query
        or "rain bar chart" in query
        or "rain or no rain" in query
        or "rainy or not" in query
    ):
        tool = "plot_rainy_vs_non_rainy()"
        chart_url = tools.plot_rainy_vs_non_rainy()
        msg = _fmt_text(tool, ["Generated **rainy vs non-rainy** day counts."])
        return {"ok": True, "kind": "chart", "tool": tool, "message": msg, "chart_url": chart_url}

    if (
        "show snowy vs non-snowy" in query
        or "snowy vs non-snowy" in query
        or "snow distribution" in query
        or "snowy versus" in query
        or "show snowy day" in query
        or "show snow day" in query
        or "snowy day chart" in query
        or "snow day chart" in query
        or "snow days chart" in query
        or "chart snow" in query
        or "snow vs no snow" in query
        or "snow or no snow" in query
        or "snowy or not" in query
    ):
        tool = "plot_snowy_vs_non_snowy()"
        chart_url = tools.plot_snowy_vs_non_snowy()
        msg = _fmt_text(tool, ["Generated **snowy vs non-snowy** day counts."])
        return {"ok": True, "kind": "chart", "tool": tool, "message": msg, "chart_url": chart_url}

    # --- Station / map (text) ---
    wants_map = (
        "show map" in query
        or "show me the map" in query
        or "see the map" in query
        or "open map" in query
        or "station on map" in query
        or "where is the station" in query
        or "where is the weather station" in query
        or "where's the station" in query
        or "wheres the station" in query
        or "where's the weather station" in query
        or "station location" in query
        or "station coordinates" in query
        or (("weather station" in query or "the station" in query) and ("where" in query or "map" in query or "location" in query))
        or query
        in (
            "map",
            "location",
            "coordinates",
            "latitude and longitude",
            "lat and lon",
            "gps",
        )
        or ("coordinates" in query and len(query) < 100)
        or ("latitude" in query and "longitude" in query)
        or (
            "map" in query
            and len(query) < 52
            and any(x in query for x in ("show", "see", "open", "view", "where", "find"))
        )
    )
    if wants_map:
        info = tools.get_station_info()
        tool = "get_station_info()"
        msg = _fmt_text(
            tool,
            [
                f"**{info['station_name']}**",
                f"**Latitude:** {info['latitude']:.5f}°",
                f"**Longitude:** {info['longitude']:.5f}°",
                f"**Elevation:** {info['elevation_ft']} ft",
                "",
                "The **interactive map** in the sidebar uses these same coordinates.",
                f"OpenStreetMap (new tab): https://www.openstreetmap.org/?mlat={info['latitude']}&mlon={info['longitude']}#map=14/{info['latitude']}/{info['longitude']}",
            ],
        )
        return {"ok": True, "kind": "text", "tool": tool, "message": msg, "chart_url": None}

    # Fallback
    hint = (
        "Try **total precipitation** / **total snow**, **rainy or snowy days**, **no rain/snow**, "
        "**date range**, **weather on 2026-03-10**, **highest precipitation**, or charts like "
        "**show precipitation trend** / **show snow day** (snowy vs non-snowy bar). "
        "Type **help**, or use the **quick prompts** below. **Coordinates** are on the **map** in the sidebar."
    )
    return {
        "ok": False,
        "kind": "error",
        "tool": None,
        "message": _fmt_text(None, ["No matching tool found for this query.", "", hint]),
        "chart_url": None,
    }
