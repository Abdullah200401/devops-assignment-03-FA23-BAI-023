"""Report receiver for the Jenkins pipeline.

Listens on port 5001, accepts a JSON report at POST /report,
stores it and prints a short summary in the terminal.
"""

import json
import os
from datetime import datetime

from flask import Flask, jsonify, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
LATEST_FILE = os.path.join(BASE_DIR, "testreport.json")

app = Flask(__name__)


def receive(payload):
    """Store the report and return the saved record."""
    os.makedirs(REPORTS_DIR, exist_ok=True)
    record = dict(payload)
    record["received_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(LATEST_FILE, "w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=2, ensure_ascii=False)

    build_id = str(record.get("build_id") or record.get("build_number") or "unknown")
    history = os.path.join(REPORTS_DIR, "report_%s.json" % build_id)
    with open(history, "w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=2, ensure_ascii=False)
    return record


@app.route("/report", methods=["POST"])
def report():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"status": "error", "message": "JSON object required"}), 400

    record = receive(payload)

    print("=" * 58)
    print("NEW TEST REPORT RECEIVED")
    print("=" * 58)
    print("Project      :", record.get("project", "unknown"))
    print("Build Status :", record.get("status", "unknown"))
    print("Commit SHA   :", record.get("commit_sha", "unknown"))
    print("Build ID     :", record.get("build_id", "unknown"))
    print("Total Tests  :", record.get("total", 0))
    print("Passed       :", record.get("passed", 0))
    print("Failed       :", record.get("failed", 0))
    print("Saved To     :", LATEST_FILE)
    print("=" * 58, flush=True)

    return jsonify({"status": "received", "build_id": record.get("build_id")}), 200


@app.route("/", methods=["GET"])
def latest():
    if not os.path.exists(LATEST_FILE):
        return jsonify({"status": "waiting", "message": "No report received yet"})
    with open(LATEST_FILE, "r", encoding="utf-8") as handle:
        return jsonify(json.load(handle))


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("RECEIVER_PORT", "5001"))
    print("Report receiver listening on port %d (POST /report)" % port, flush=True)
    app.run(host="0.0.0.0", port=port, debug=False)
