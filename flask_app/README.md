# Buffalo Weather MCP Assistant

A presentation-ready Flask web app that demonstrates an **MCP-style workflow** on real Buffalo, NY weather data. Natural-language questions are **routed to Python tools** that read `Buffalo_Weather_Cleaned.csv` and return numeric answers or **matplotlib** charts.

## What MCP means here

**Model Context Protocol (MCP)** describes connecting an AI assistant to **external tools** and **real data**. In this project we simulate that pattern in code:

**User question → tool routing → dataset query → real answer (text or chart)**

The notebook `MCP_DEMO_Buffalo Weather.ipynb` introduces the same concepts; this app refactors those ideas into a modular backend and a polished UI.

## Features

- Dark, responsive UI with gradient header, glass-style panels, **quick prompts**, and an expandable **“All question shortcuts”** list
- **Interactive map** (Leaflet + dark Carto tiles) at `/` sidebar — pin uses the same **latitude / longitude** as the CSV; metadata from `GET /api/station`
- REST endpoint `POST /api/chat` that returns JSON (message, optional chart URL, tool name)
- Text tools: precipitation & snow totals, counts, date lookup, date range, max precipitation day, **station / coordinates** answers
- Chart tools: precipitation trend, snow trend, rainy vs non-rainy, snowy vs non-snowy (with extra casual phrasing like **“show snow day”**)
- Type **help** in chat for a categorized reminder of what you can ask
- Charts saved under `static/charts/` for display in the chat

## Screenshots

Place UI captures in the parent folder at `../report_assets/` (see course report). Typical views:

- Home screen with hero and sidebar  
- Assistant answering a text question (tool badge visible)  
- Assistant showing a chart card  

## Local setup

**Prerequisites:** Python 3.10+ recommended.

```bash
cd flask_app
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

The app loads `data/Buffalo_Weather_Cleaned.csv` when present (recommended for GitHub clones).  
If that file is missing, it falls back to `..\Buffalo_Weather_Cleaned.csv` next to the `flask_app` folder.

To use another file:

```bash
set BUFFALO_WEATHER_CSV=C:\path\to\your.csv
```

## Run

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

## Usage

1. Type a question or click a **suggested** chip.  
2. The assistant shows which **tool** ran and the answer.  
3. Chart requests render an image below the reply.  
4. Use **Clear chat** to reset the thread (UI only).

## Supported questions (examples)

| Type | Example |
|------|---------|
| Text | What is the total precipitation? |
| Text | How many rainy days are there? |
| Text | How many snowy days are there? |
| Text | What is the weather on 2026-03-10? |
| Text | Which day had the highest precipitation? |
| Text | What is the date range of the dataset? |
| Text | How many days had no rain? / no snow? |
| Chart | Show precipitation trend |
| Chart | Show snow trend |
| Chart | Show rainy vs non-rainy |
| Chart | Show snowy vs non-snowy |

Unsupported wording returns a short help message with suggested topics.

## Project layout

```
flask_app/
  app.py
  data/
    Buffalo_Weather_Cleaned.csv
  templates/index.html
  static/css/style.css
  static/js/app.js
  static/charts/     # generated PNGs (gitignored)
  utils/
    data_loader.py
    tools.py
    router.py
```

## Suggested GitHub repository name

`buffalo-weather-mcp-assistant`

## License

Educational use (course / demo).
