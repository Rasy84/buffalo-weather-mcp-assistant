"""
Capture screenshots for the report (requires Flask app + Playwright).

Usage (from MCP folder, after pip install playwright && playwright install chromium):

  pip install flask pandas matplotlib playwright requests
  cd flask_app && start python app.py in another terminal, OR use this script's server start.

Or run this script alone — it starts the app in a subprocess, then screenshots.

  python capture_screenshots.py
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve()
MCP = ROOT.parent
FLASK_DIR = MCP / "flask_app"
OUT = MCP / "report_assets"


def wait_http(url: str, timeout: float = 30.0) -> bool:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            urlopen(url, timeout=1)
            return True
        except URLError:
            time.sleep(0.3)
    return False


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    popen_kw: dict = {
        "stdout": subprocess.DEVNULL,
        "stderr": subprocess.DEVNULL,
    }
    if sys.platform == "win32":
        popen_kw["creationflags"] = subprocess.CREATE_NO_WINDOW
    proc = subprocess.Popen([sys.executable, "app.py"], cwd=str(FLASK_DIR), **popen_kw)
    try:
        if not wait_http("http://127.0.0.1:5000/"):
            print("Server did not start in time.")
            sys.exit(1)

        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1360, "height": 900})
            page.goto("http://127.0.0.1:5000/", wait_until="networkidle")
            time.sleep(0.5)
            page.screenshot(path=str(OUT / "home.png"), full_page=True)

            page.fill("#msg-input", "What is the total precipitation?")
            page.click("#btn-send")
            time.sleep(1.2)
            page.screenshot(path=str(OUT / "chat_text.png"), full_page=True)

            page.fill("#msg-input", "Show precipitation trend")
            page.click("#btn-send")
            time.sleep(1.5)
            page.screenshot(path=str(OUT / "chat_chart.png"), full_page=True)

            page.fill("#msg-input", "What is the date range of the dataset?")
            page.click("#btn-send")
            time.sleep(1.0)
            page.screenshot(path=str(OUT / "chat_mix.png"), full_page=True)

            browser.close()
        print(f"Screenshots saved under {OUT}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    main()
