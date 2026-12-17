"""Capture real web pages for the assignment evidence with headless Edge.

The browser is driven over the DevTools protocol, so it renders the actual
pages (Jenkins, the Flask portal) at full size.

Usage:
    python scripts/shoot.py portal
    python scripts/shoot.py jenkins
    python scripts/shoot.py all
"""

import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request

import websocket

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(BASE_DIR, "screenshots")
PORT = 9333
EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
JENKINS = os.environ.get("JENKINS_URL", "http://localhost:8081")
PORTAL = "http://localhost:5000"
JOB = JENKINS + "/job/FA23-BAI-023-DevOps-Assignment-03"
USER = "Muhammad Usman"
REG = "FA23-BAI-023"
TITLE = "DevOps Assignment 03"
REPO = "https://github.com/Abdullah200401/devops-assignment-03-FA23-BAI-023"


def find_browser():
    for path in EDGE_CANDIDATES:
        if os.path.exists(path):
            return path
    raise SystemExit("No Edge or Chrome found")


class Browser:
    def __init__(self):
        profile = os.path.join(tempfile.gettempdir(), "edge-shoot-profile")
        self.proc = subprocess.Popen(
            [
                find_browser(),
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--no-first-run",
                "--disable-features=Translate",
                "--remote-debugging-port=%d" % PORT,
                "--user-data-dir=%s" % profile,
                "--window-size=1400,1000",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        url = self._page_target()
        self.ws = websocket.create_connection(url, timeout=30)
        self.seq = 0
        self.cmd("Page.enable")
        self.cmd("Runtime.enable")
        self.set_viewport(1400, 1000)

    def _page_target(self):
        deadline = time.time() + 30
        while time.time() < deadline:
            try:
                data = json.load(urllib.request.urlopen("http://127.0.0.1:%d/json" % PORT))
                for item in data:
                    if item.get("type") == "page":
                        return item["webSocketDebuggerUrl"]
            except Exception:
                pass
            time.sleep(0.3)
        raise SystemExit("DevTools endpoint did not start")

    def cmd(self, method, **params):
        self.seq += 1
        self.ws.send(json.dumps({"id": self.seq, "method": method, "params": params}))
        while True:
            message = json.loads(self.ws.recv())
            if message.get("id") == self.seq:
                if "error" in message:
                    raise RuntimeError("%s: %s" % (method, message["error"]))
                return message.get("result", {})

    def set_viewport(self, width, height):
        self.cmd(
            "Emulation.setDeviceMetricsOverride",
            width=width,
            height=height,
            deviceScaleFactor=1,
            mobile=False,
        )

    def goto(self, url, wait=1.2):
        self.cmd("Page.navigate", url=url)
        deadline = time.time() + 25
        while time.time() < deadline:
            state = self.js("document.readyState")
            if state == "complete":
                break
            time.sleep(0.2)
        time.sleep(wait)

    def js(self, expression):
        result = self.cmd(
            "Runtime.evaluate",
            expression=expression,
            returnByValue=True,
            awaitPromise=True,
        )
        return result.get("result", {}).get("value")

    def shot(self, name):
        data = self.cmd("Page.captureScreenshot", format="png")["data"]
        path = os.path.join(SHOTS, name)
        with open(path, "wb") as handle:
            handle.write(base64.b64decode(data))
        print("saved", name)

    def close(self):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()


def portal(b):
    b.set_viewport(1400, 900)
    b.goto(PORTAL)
    b.js(
        """(() => {
            const set = (id, value) => {
                const el = document.getElementById(id);
                el.value = value;
                el.dispatchEvent(new Event('input', {bubbles:true}));
            };
            set('student_name', %s);
            set('registration_number', %s);
            set('assignment_title', %s);
            set('submission_url', %s);
            document.getElementById('submission_url').blur();
            return true;
        })()"""
        % (json.dumps(USER), json.dumps(REG), json.dumps(TITLE), json.dumps(REPO))
    )
    time.sleep(0.4)
    b.shot("03_submission_form.png")

    b.js("document.querySelector('form').submit()")
    time.sleep(1.5)
    b.goto(PORTAL, 0.8)
    b.shot("04_saved_submission.png")


def jenkins_login(b):
    b.set_viewport(1400, 1000)
    b.goto(JENKINS + "/login")
    b.js(
        """(() => {
            document.getElementById('j_username').value = 'admin';
            document.getElementById('j_password').value = 'admin123';
            return true;
        })()"""
    )
    b.js("document.querySelector('form[name=login]').submit()")
    time.sleep(3)
    print("logged in:", b.js("document.title"))


def jenkins(b):
    jenkins_login(b)
    b.set_viewport(1400, 1000)

    b.goto(JENKINS + "/", 2)
    b.shot("10_jenkins_dashboard.png")

    b.goto(JENKINS + "/manage/pluginManager/installed", 2.5)
    b.shot("07_jenkins_plugins.png")

    b.goto(JENKINS + "/computer/fa23bai023-agent/configure", 2)
    b.shot("08_node_configuration.png")

    b.goto(JOB + "/", 2)
    b.shot("11_pipeline_job.png")

    b.goto(JOB + "/1/", 2)
    b.shot("13_scm_triggered_build.png")

    b.goto(JOB + "/1/console", 2)
    b.shot("15_jenkins_console_success.png")

    b.goto(JOB + "/1/", 1.5)
    b.js("window.scrollTo(0, document.body.scrollHeight)")
    time.sleep(0.5)
    b.shot("16_build_artifacts.png")


def node_page(b, filename):
    jenkins_login(b)
    b.set_viewport(1400, 1000)
    b.goto(JENKINS + "/computer/fa23bai023-agent/", 2.5)
    b.shot(filename)


def build_page(b, build_no, filename, scroll=False):
    jenkins_login(b)
    b.set_viewport(1400, 1000)
    b.goto("%s/%s/" % (JOB, build_no), 2.5)
    if scroll:
        b.js("window.scrollTo(0, document.body.scrollHeight)")
        time.sleep(0.6)
    b.shot(filename)


def history_page(b, filename):
    jenkins_login(b)
    b.set_viewport(1400, 1000)
    b.goto(JOB + "/", 2.5)
    b.shot(filename)


def main():
    os.makedirs(SHOTS, exist_ok=True)
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    browser = Browser()
    try:
        if which in ("portal", "all"):
            portal(browser)
        if which in ("jenkins", "all"):
            jenkins(browser)
        if which == "node_offline":
            node_page(browser, "09a_agent_offline.png")
        if which == "node_online":
            node_page(browser, "09b_agent_online.png")
        if which == "build":
            build_page(browser, sys.argv[2], sys.argv[3], len(sys.argv) > 4)
        if which == "history":
            history_page(browser, sys.argv[2])
    finally:
        browser.close()


if __name__ == "__main__":
    main()
