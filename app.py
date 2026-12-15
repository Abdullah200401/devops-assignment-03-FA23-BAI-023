"""Assignment Submission Portal - DevOps Assignment 03.

A small Flask application where a student submits an assignment link.
Records are stored in a JSON file so they survive an application restart.
"""

import json
import os
from datetime import datetime
from urllib.parse import urlparse

from flask import Flask, redirect, render_template, request, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "devops-assignment-03-portal")


def data_file():
    """Path of the JSON file that holds the submissions."""
    return os.environ.get("SUBMISSIONS_FILE", os.path.join(BASE_DIR, "submissions.json"))


def load_submissions(path=None):
    """Return the stored submissions as a list."""
    path = path or data_file()
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as handle:
            records = json.load(handle)
    except (json.JSONDecodeError, OSError):
        return []
    return records if isinstance(records, list) else []


def save_submission(record, path=None):
    """Append one record and write the file back to disk."""
    path = path or data_file()
    records = load_submissions(path)
    records.append(record)
    folder = os.path.dirname(path)
    if folder and not os.path.exists(folder):
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(records, handle, indent=2, ensure_ascii=False)
    return record


def validate_url(value):
    """Return an error message, or None when the URL is acceptable."""
    if value is None or not str(value).strip():
        return "Submission URL is required."
    url = str(value).strip()
    if any(ch.isspace() for ch in url):
        return "Submission URL must not contain spaces."
    parsed = urlparse(url)
    if parsed.scheme.lower() not in ("http", "https"):
        return "Submission URL must start with http:// or https://."
    if not parsed.netloc:
        return "Submission URL must include a host name."
    hostname = parsed.hostname or ""
    if not hostname:
        return "Submission URL must include a host name."
    if hostname != "localhost" and "." not in hostname:
        return "Submission URL must include a valid host name."
    return None


def validate_submission(form):
    """Validate every field and return a dict of errors keyed by field."""
    errors = {}
    for field, label in (
        ("student_name", "Student name"),
        ("registration_number", "Registration number"),
        ("assignment_title", "Assignment title"),
    ):
        if not str(form.get(field, "")).strip():
            errors[field] = label + " is required."
    url_error = validate_url(form.get("submission_url"))
    if url_error:
        errors["submission_url"] = url_error
    return errors


def build_record(form):
    """Create the record that is written to storage."""
    return {
        "student_name": form.get("student_name", "").strip(),
        "registration_number": form.get("registration_number", "").strip(),
        "assignment_title": form.get("assignment_title", "").strip(),
        "submission_url": form.get("submission_url", "").strip(),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


@app.route("/", methods=["GET"])
def index():
    return render_template(
        "index.html", submissions=load_submissions(), errors={}, form={}
    )


@app.route("/submit", methods=["POST"])
def submit():
    form = request.form.to_dict()
    errors = validate_submission(form)
    if errors:
        return (
            render_template(
                "index.html",
                submissions=load_submissions(),
                errors=errors,
                form=form,
            ),
            400,
        )
    save_submission(build_record(form))
    return redirect(url_for("index"))


@app.route("/health")
def health():
    return {"status": "ok", "submissions": len(load_submissions())}


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
