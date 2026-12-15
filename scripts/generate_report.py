"""Build the consolidated test report that Jenkins and the receiver use."""

import json
import os
import sys
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_json(path, default):
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (json.JSONDecodeError, OSError):
        return default


def read_text(path, default=""):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read().strip()


def main():
    results = read_json(os.path.join(BASE_DIR, "pytest-results.json"), {})
    summary = results.get("summary", {})
    total = int(summary.get("total", 0))
    passed = int(summary.get("passed", 0))
    failed = int(summary.get("failed", 0)) + int(summary.get("error", 0))
    skipped = int(summary.get("skipped", 0))

    exit_code = read_text(os.path.join(BASE_DIR, "pytest-exit-code.txt"), "1")
    try:
        exit_code_value = int(exit_code or 1)
    except ValueError:
        exit_code_value = 1

    status = "SUCCESS" if exit_code_value == 0 and failed == 0 and total > 0 else "FAILURE"

    tests = []
    for item in results.get("tests", []):
        outcome = item.get("outcome", "unknown")
        tests.append(
            {
                "name": item.get("nodeid", "").split("::")[-1],
                "nodeid": item.get("nodeid", ""),
                "outcome": outcome,
                "duration": round(float(item.get("duration", 0)), 4),
            }
        )

    report = {
        "project": "DevOps Assignment 03 - Assignment Submission Portal",
        "registration_number": "FA23-BAI-023",
        "student_name": "Muhammad Usman",
        "status": status,
        "build_id": os.environ.get("BUILD_NUMBER", "local"),
        "build_url": os.environ.get("BUILD_URL", ""),
        "commit_sha": read_text(os.path.join(BASE_DIR, "commit_sha.txt"), "local"),
        "branch": os.environ.get("GIT_BRANCH", "main"),
        "total": total,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "exit_code": exit_code_value,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "tests": tests,
    }

    with open(os.path.join(BASE_DIR, "testreport.json"), "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)

    print(
        "[generate_report] %s | total=%d passed=%d failed=%d"
        % (status, total, passed, failed)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
