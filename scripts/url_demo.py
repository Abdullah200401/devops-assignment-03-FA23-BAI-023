"""Print how the portal validator treats a set of example URLs.

Usage: python scripts/url_demo.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import validate_url  # noqa: E402

CASES = [
    "https://github.com/student/repo",
    "http://example.com/assignment",
    "https://github.com/student/repo/tree/main",
    "http://localhost:8080/job/assignment",
    "github.com/student/repo",
    "ftp://example.com/file.zip",
    "javascript:alert(1)",
    "https:///missing-host",
    "",
    "https://invalidsite",
]


def main():
    accepted = 0
    for url in CASES:
        error = validate_url(url)
        if error is None:
            accepted += 1
            print("ACCEPTED   %s" % url)
        else:
            print("REJECTED   %s  ->  %s" % (url or "(empty)", error))
    print("")
    print("%d accepted, %d rejected" % (accepted, len(CASES) - accepted))
    return 0


if __name__ == "__main__":
    sys.exit(main())
