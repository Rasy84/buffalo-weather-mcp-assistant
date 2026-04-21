"""
Generate Buffalo_Weather_MCP_Report.docx in the MCP folder.
Run after capturing screenshots into report_assets/.

Optional PDF via docx2pdf if installed and Word is available:
  pip install docx2pdf
  python build_report.py --pdf
"""

from __future__ import annotations

import argparse
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "report_assets"
OUT_DOCX = ROOT / "Buffalo_Weather_MCP_Report.docx"
OUT_PDF = ROOT / "Buffalo_Weather_MCP_Report.pdf"

GITHUB_PLACEHOLDER = "https://github.com/your-username/buffalo-weather-mcp-assistant"


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        run.font.name = "Calibri"


def add_para(doc: Document, text: str, bold: bool = False) -> None:
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(11)
    run.font.name = "Calibri"


def add_image_if_exists(doc: Document, path: Path, caption: str) -> None:
    if path.is_file():
        doc.add_picture(str(path), width=Inches(5.8))
        add_para(doc, caption, bold=False)
    else:
        add_para(doc, f"[Screenshot not found: {path.name} — run capture_screenshots.py]", bold=True)


def build_docx() -> None:
    doc = Document()
    t = doc.add_heading("Buffalo Weather MCP Assistant", 0)

    add_heading(doc, "1. Project title", 1)
    add_para(doc, "Buffalo Weather MCP Assistant — a Flask web application that answers questions using a cleaned Buffalo weather CSV and demonstrates an MCP-style tool workflow.")

    add_heading(doc, "2. Objective", 1)
    add_para(
        doc,
        "The objective is to give non-technical viewers a clear, interactive demo: users ask questions in English, "
        "the system routes each question to a specific Python function (tool), and responses are grounded in the real dataset—"
        "including charts when appropriate.",
    )

    add_heading(doc, "3. What is MCP?", 1)
    add_para(
        doc,
        "MCP stands for Model Context Protocol. It is a way for an assistant to connect to external tools and data sources "
        "instead of relying only on memorized training data. In practice, the assistant chooses a tool, the tool reads data or runs code, "
        "and the true result is returned to the user.",
    )

    add_heading(doc, "4. How MCP works in this project", 1)
    add_para(
        doc,
        "In this demo, MCP-style workflow is implemented as: user question → smart routing (router.py) → Python tool (tools.py) → "
        "pandas operations on Buffalo_Weather_Cleaned.csv → text answer or saved matplotlib chart returned to the browser.",
    )

    add_heading(doc, "5. Dataset description", 1)
    add_para(
        doc,
        "The official dataset for the app is Buffalo_Weather_Cleaned.csv. Columns include latitude, longitude, elevation, date, precipitation, and snow. "
        "Each row is one daily observation at the Buffalo station location used in the course notebook.",
    )

    add_heading(doc, "6. Data cleaning summary", 1)
    add_para(
        doc,
        "Following the course notebook, raw station data were reduced to these core fields; dates were parsed as datetimes; "
        "missing snow values were treated as zero for analysis; attribute columns were removed so the file is easy to load in Flask and pandas.",
    )

    add_heading(doc, "7. MCP-style tools implemented", 1)
    bullets = [
        "get_total_precipitation() — sum of daily precipitation",
        "count_rainy_days() / count_snowy_days() — days with rain or snow",
        "count_no_rain_days() / count_no_snow_days() — zero precipitation or zero snow",
        "get_weather_by_date() — lookup one day",
        "get_max_precipitation_day() — highest daily precipitation",
        "get_date_range() — first and last dates in the file",
        "plot_precipitation_trend(), plot_snow_trend() — line charts over time",
        "plot_rainy_vs_non_rainy(), plot_snowy_vs_non_snowy() — bar charts of day counts",
    ]
    for b in bullets:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(b).font.name = "Calibri"

    add_heading(doc, "8. Flask UI features", 1)
    add_para(
        doc,
        "The UI uses a dark dashboard layout with a gradient hero, glass-style panels, typography (DM Sans / Outfit), "
        "a chat transcript, suggested-question chips, a clear-chat control, and a sidebar that explains the MCP flow.",
    )

    add_heading(doc, "9. Chart features", 1)
    add_para(
        doc,
        "Charts use matplotlib with a dark-friendly palette, bold titles, rotated date labels when needed, and PNG export to static/charts for display in the chat.",
    )

    add_heading(doc, "10. Example supported questions", 1)
    examples = [
        "What is the total precipitation?",
        "How many rainy days are there?",
        "Show precipitation trend",
        "Show rainy vs non-rainy",
    ]
    for e in examples:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(e).font.name = "Calibri"

    add_heading(doc, "11. GitHub repository link", 1)
    add_para(doc, f"Placeholder: {GITHUB_PLACEHOLDER}")

    add_heading(doc, "12. Screenshots", 1)
    add_para(doc, "The following images illustrate the running application.")

    shots = [
        ("home.png", "Home screen — header, chat area, and MCP workflow sidebar."),
        ("chat_text.png", "Assistant answering a text question with the selected tool shown."),
        ("chat_chart.png", "Assistant returning a chart response."),
        ("chat_mix.png", "Additional successful interaction."),
    ]
    for fname, cap in shots:
        add_image_if_exists(doc, ASSETS / fname, cap)

    add_heading(doc, "13. Conclusion", 1)
    add_para(
        doc,
        "This project ties together data cleaning, structured analytics, and an MCP-inspired tool layer inside a Flask chat UI. "
        "It is suitable for classroom demonstration and shows how real weather measurements drive every answer and visualization.",
    )

    doc.save(OUT_DOCX)
    print(f"Wrote {OUT_DOCX}")


def try_pdf() -> None:
    try:
        from docx2pdf import convert

        convert(str(OUT_DOCX), str(OUT_PDF))
        print(f"Wrote {OUT_PDF}")
    except Exception as e:
        print("PDF export skipped:", e)
        print("Install docx2pdf and Microsoft Word on Windows, or export PDF manually from Word.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", action="store_true", help="Also try docx2pdf export")
    args = parser.parse_args()
    ASSETS.mkdir(parents=True, exist_ok=True)
    build_docx()
    if args.pdf:
        try_pdf()


if __name__ == "__main__":
    main()
