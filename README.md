# Buffalo Weather MCP — full course package

This repository includes the **Flask chat app**, original **Jupyter notebook**, **cleaned dataset**, **report** (Word + PDF), screenshot assets, and helper scripts.

## Repository layout

| Path | Description |
|------|-------------|
| **`flask_app/`** | **Buffalo Weather MCP Assistant** — run the web app from here (see `flask_app/README.md`). |
| `MCP_DEMO_Buffalo Weather.ipynb` | Course notebook: MCP intro, cleaning, tools, routing. |
| `Buffalo_Weather_Cleaned.csv` | Main cleaned dataset (also copied under `flask_app/data/`). |
| `Buffalo Weather.csv` | Original raw extract (reference). |
| `Buffalo_Weather_Cleaned.xlsx` | Excel copy of cleaned data (optional). |
| `build_report.py` | Builds `Buffalo_Weather_MCP_Report.docx`. |
| `capture_screenshots.py` | Headless screenshots into `report_assets/` (needs Playwright). |
| `requirements-report.txt` | Extra deps for report + screenshots (`python-docx`, `playwright`). |
| `report_assets/` | Screenshots used in the written report. |
| `Buffalo_Weather_MCP_Report.docx` / `.pdf` | Submitted report documents. |

## Run the Flask app

```bash
cd flask_app
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000**.

## Report toolchain (optional)

```bash
pip install -r requirements-report.txt
python capture_screenshots.py
python build_report.py
python build_report.py --pdf
```

## License / course use

Educational use (DSA 502). Dataset and app are for demonstration.

## GitHub

Repository: **buffalo-weather-mcp-assistant** — this monorepo replaces the earlier layout that contained only `flask_app/` files at the repository root. Clone and `cd flask_app` to run the application.
