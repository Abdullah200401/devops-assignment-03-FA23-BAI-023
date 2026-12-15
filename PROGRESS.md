# PROGRESS — DevOps Assignment 03 (FA23-BAI-023)

Last updated: 2026-12-15

## Checklist

| # | Step | Status |
| --- | --- | --- |
| 0 | Environment inspection | Done |
| 1 | Automated test suite | 21 passed |
| 2 | Docker volumes | `fa23bai023-jenkins-home`, `fa23bai023-agent-workspace` |
| 3 | Submit assignment details | Pending browser capture |
| 4 | Saved submission record | Pending browser capture |
| 5 | Docker images | `fa23bai023-jenkins`, `fa23bai023-jenkins-agent` built |
| 6 | Containers running | Controller + agent up |
| 7 | Jenkins plugins | Installed in controller image |
| 8 | Node settings | Agent node configured |
| 9 | Node availability | Agent online |
| 10 | Jenkins dashboard | Pending screenshot |
| 11 | Pipeline job | `FA23-BAI-023-DevOps-Assignment-03` created |
| 12 | Report receiver | Running on port 5001 |
| 13 | SCM-triggered build | Pending first build |
| 14 | Report received | Pending first build |
| 15 | Console result | Pending |
| 16 | Pipeline artifacts | Pending |
| 17 | Docker from PowerShell | Pending screenshot |
| 18 | Container resource usage | Pending screenshot |
| 19 | Failed run | Pending |
| 20 | URL validation tests | Tests written and passing |
| 21 | Final results and artifacts | Pending |

## Reused from the laptop

- Python 3.12, Flask 3.1.3, pytest 9.2.0, Git 2.51.2
- Docker Desktop and engine 29.10.1
- `jenkins/jenkins:lts-jdk21` controller image
- `fa23-ai-053-agent-image` (JDK 21) as the agent base
- Windows Credential Manager GitHub login
- Previous assignment resources preserved untouched

## Files created

`app.py`, `receiver.py`, `send_report.py`, `templates/index.html`, `tests/test_app.py`,
`Jenkinsfile`, `Dockerfile.agent`, `Dockerfile.controller`, `pytest.ini`, `requirements.txt`,
`scripts/generate_report.py`, `scripts/setup_jenkins_docker.ps1`, `scripts/create_jenkins_job.ps1`,
`jenkins/init.groovy.d/01-bootstrap.groovy`, `jenkins/fa23bai023-pipeline-config.xml`,
`README.md`, `ENVIRONMENT.md`, `PROGRESS.md`

## Services

| Service | Address |
| --- | --- |
| Portal | http://localhost:5000 |
| Receiver | http://localhost:5001/report |
| Jenkins | http://localhost:8080 |

## Containers

- `fa23bai023-jenkins` — controller, 2 CPU / 2 GB, 0 executors
- `fa23bai023-agent` — Linux agent, 1 CPU / 1 GB, label `fa23bai023-agent`

## Test results

21 passed, 0 failed. Artifacts: `pytest-results.json`, `test-results.xml`, `pytest-exit-code.txt`, `testreport.json`.

## Errors and resolutions

1. Docker Desktop stopped → started, engine 29.10.1.
2. Debian pip refused `--upgrade pip` (`uninstall-no-record-file`) → removed the upgrade step.
3. Agent JDK 17 failed against Jenkins 2.580 (Java 21) → rebuilt on the JDK 21 base image.
4. Jenkins setup wizard blocked API access → started with `runSetupWizard=false`.
5. Admin login rejected → stale duplicate user record removed, account recreated.
6. `No valid crumb` on REST calls → one web session for crumb and request.
7. `reports\` folder missing broke the first build logs → folders created up front.

## Next action

Push the documentation commit and confirm that Jenkins starts the build from the SCM poll.
