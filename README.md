# Assignment 03 — DevOps Assignment Submission Portal

**Student:** Muhammad Usman · **Registration:** FA23-BAI-023 · **Subject:** DevOps · **Submitted to:** Sir Babar Shahzad

A small Flask portal where a student submits an assignment link. The project is built, tested and
delivered by a Jenkins pipeline that runs on a dedicated Linux build agent in Docker and reports
results back to a local receiver.

---

## 1. Project overview

| Part | Purpose |
| --- | --- |
| `app.py` | Flask portal: form, field validation, JSON storage, saved-submission table |
| `tests/test_app.py` | 21 automated tests (URL rules, required fields, saving, persistence) |
| `receiver.py` | Report receiver on port 5001 that stores the latest pipeline report |
| `send_report.py` | Sends `testreport.json` to the receiver |
| `Jenkinsfile` | 8-stage pipeline that runs on the build agent |
| `Dockerfile.agent` | Linux build agent image (Java 21, Python, pip, Git) |
| `Dockerfile.controller` | Jenkins controller image with the required plugins |

## 2. Architecture

```mermaid
flowchart LR
    Dev[Developer] -->|push| GH[GitHub repository]
    GH -->|SCM poll every minute| JC[Jenkins controller<br/>container 127.0.0.1:8081]
    JC -->|build job| JA[Linux build agent<br/>container fa23bai023-agent]
    JA -->|pytest + reports| ART[Archived artifacts]
    JA -->|POST /report| RR[Report receiver<br/>Windows host :5001]
    PORTAL[Flask portal :5000] --> STORE[(submissions.json)]
```

The controller has **zero** built-in executors, so every build really runs on the agent.
The agent reaches the Windows host through `host.docker.internal`.

## 3. Prerequisites

- Windows 10/11 with Docker Desktop (Linux containers)
- Python 3.12+ with Flask and pytest
- Git and a GitHub account
- Ports 5000 (portal), 5001 (receiver), 8081 (Jenkins UI) and 50001 (agent channel) free.
  Port 8080 is avoided on purpose because another Jenkins instance may already be using it on a shared laptop.

## 4. Project structure

```text
Assignment_03/
├── app.py                  Flask portal
├── receiver.py             Report receiver (port 5001)
├── send_report.py          POSTs testreport.json to the receiver
├── requirements.txt        Python dependencies
├── pytest.ini              pytest configuration
├── Jenkinsfile             CI pipeline (8 stages)
├── Dockerfile.agent        Build-agent image
├── Dockerfile.controller   Jenkins controller image
├── templates/index.html    Portal page
├── tests/test_app.py       21 automated tests
├── scripts/                Setup, report and job scripts
├── jenkins/                Bootstrap Groovy + job configuration
├── reports/                Received reports and logs
├── screenshots/            Evidence for the 21 assignment steps
└── documentation/          Assignment_03.docx and Assignment_03.pdf
```

## 5. Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 6. Start the application

```powershell
python app.py            # portal on http://localhost:5000
python receiver.py       # report receiver on http://localhost:5001
```

## 7. Automated tests

```powershell
python -m pytest -v
python -m pytest -v --json-report --json-report-file=pytest-results.json --junitxml=test-results.xml
python scripts/generate_report.py
```

Result: **21 passed**.

## 8. Docker configuration

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_jenkins_docker.ps1
```

| Resource | Name |
| --- | --- |
| Network | `fa23bai023-jenkins-net` |
| Controller volume | `fa23bai023-jenkins-home` |
| Agent workspace volume | `fa23bai023-agent-workspace` |
| Controller container | `fa23bai023-jenkins` (2 CPU, 2 GB) |
| Agent container | `fa23bai023-agent` (1 CPU, 1 GB) |

Ports: `127.0.0.1:8081` controller UI, `127.0.0.1:50001` agent channel (localhost only). The setup script accepts `-JenkinsPort` and `-AgentPort` if different ports are needed. On the shared laptop port 8080 is held by another student's Jenkins (`fa23-ai-053-jenkins-controller`), which is left untouched; this project's containers, volumes and network all keep the `fa23bai023-` prefix.

## 9. Jenkins controller and agent

- Controller URL: http://localhost:8081 (local lab account `admin` / `admin123`; an additional local account `m usman` is configured with the password chosen by the owner)
- Plugins: Pipeline, Git, GitHub, GitHub Branch Source, JUnit, Credentials Binding,
  SSH Build Agents, Timestamper, Workspace Cleanup, Pipeline Stage View, Matrix Auth
- Agent label: `fa23bai023-agent`, one executor, remote directory `/home/jenkins/agent`
- The controller runs zero executors; the bootstrap script registers the agent automatically

## 10. Pipeline stages

1. Checkout source (records the commit SHA)
2. Prepare Python environment
3. Install dependencies
4. Run the 21 automated tests
5. Generate `pytest-results.json`, `test-results.xml`, `pytest-exit-code.txt`, `testreport.json`
6. Publish JUnit results
7. Send the report to the receiver
8. Archive artifacts (also in `post { always { … } }`, so failed runs keep their evidence)

A failing test suite makes the build fail (`pytest-exit-code.txt` drives the status).

## 11. Report receiver

`POST /report` with a JSON body. The receiver validates the body, prints
`NEW TEST REPORT RECEIVED` with status, commit SHA, build ID and test counts, saves
`testreport.json` and keeps a copy in `reports/report_<build>.json`.

```powershell
python send_report.py
```

## 12. GitHub integration

- Repository: https://github.com/Abdullah200401/devops-assignment-03-FA23-BAI-023
- Jenkins credential id: `fa23bai023-github`
- Job: `FA23-BAI-023-DevOps-Assignment-03`

## 13. SCM polling

The job polls `*/main` every minute on the isolated controller at http://localhost:8081. A push starts a build automatically; the build page shows **Started by an SCM change**.

## 14. Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| Agent offline, `UnsupportedClassVersionError` | Agent JDK older than the controller | Use a JDK 21 agent image |
| Login rejects `admin123` | Duplicate `users/admin_*` folders | Remove the folders and recreate the account |
| `No valid crumb` on REST calls | Crumb from another session | Use one web session for crumb and request |
| Receiver unreachable from a container | Wrong host name | Use `host.docker.internal:5001` |
| Port already in use | Another service holds it | `Get-NetTCPConnection -LocalPort 5000` |

## 15. Final verified results

- Automated tests: 21 passed
- Successful build, failed build and recovery build all triggered by SCM changes
- JUnit results and archived artifacts available for every build
- Report receiver stored the report of each build
- Re-verified on the isolated controller at http://localhost:8081 while another Jenkins stayed running untouched on 8080: agent online, pipeline SUCCESS, 21 tests passed, artifacts archived and a fresh report received
