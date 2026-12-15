"""Capture a screen region for the assignment evidence.

Usage:
    python scripts/capture.py --out screenshots/03_submission_form.png \
        --x 60 --y 0 --width 1779 --height 841

Coordinates are physical screen pixels. Use --full for the whole screen.
"""

import argparse
import ctypes

from PIL import ImageGrab


def enable_dpi_awareness():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--x", type=int, default=0)
    parser.add_argument("--y", type=int, default=0)
    parser.add_argument("--width", type=int, default=0)
    parser.add_argument("--height", type=int, default=0)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()

    enable_dpi_awareness()

    if args.full or (args.width == 0 and args.height == 0):
        image = ImageGrab.grab()
    else:
        box = (args.x, args.y, args.x + args.width, args.y + args.height)
        image = ImageGrab.grab(bbox=box)

    image.save(args.out)
    print("saved %s (%dx%d)" % (args.out, image.width, image.height))


if __name__ == "__main__":
    main()
