"""Send the generated test report to the local report receiver.

Run after the tests, usually from the Jenkins pipeline or by hand:
    python send_report.py
"""

import json
import os
import sys
from urllib import request as urlrequest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_FILE = os.path.join(BASE_DIR, "testreport.json")
TARGET = os.environ.get(
    "REPORT_RECEIVER_URL", "http://host.docker.internal:5001/report"
)


def send(report, target=TARGET):
    body = json.dumps(report).encode("utf-8")
    req = urlrequest.Request(
        target, data=body, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urlrequest.urlopen(req, timeout=15) as response:
        return response.status, response.read().decode("utf-8")


def main():
    if not os.path.exists(REPORT_FILE):
        print("[send_report] %s not found" % REPORT_FILE)
        return 1
    with open(REPORT_FILE, "r", encoding="utf-8") as handle:
        report = json.load(handle)
    try:
        status, body = send(report)
    except Exception as exc:  # network problems are reported, not hidden
        print("[send_report] could not reach the receiver at %s: %s" % (TARGET, exc))
        return 1
    print("[send_report] sent to %s -> HTTP %s %s" % (TARGET, status, body))
    return 0


if __name__ == "__main__":
    sys.exit(main())
