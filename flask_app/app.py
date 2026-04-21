"""Buffalo Weather MCP Assistant — Flask entry point."""

from __future__ import annotations

import os

from flask import Flask, jsonify, render_template, request

from utils.data_loader import load_dataset
from utils.router import route_user_query
from utils.tools import get_station_info


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["JSON_SORT_KEYS"] = False

    csv_override = os.environ.get("BUFFALO_WEATHER_CSV")
    load_dataset(csv_override)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.post("/api/chat")
    def chat():
        payload = request.get_json(silent=True) or {}
        message = payload.get("message", "")
        if not isinstance(message, str):
            message = str(message)
        result = route_user_query(message)
        return jsonify(result)

    @app.get("/api/station")
    def station():
        """Lat/lon/elevation for the map (same for every row in the cleaned CSV)."""
        return jsonify(get_station_info())

    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=True)
