# PROGRESS — DevOps Assignment 03 (FA23-BAI-023)

Last updated: 2026-12-17

## Checklist

| # | Step | Status |
| --- | --- | --- |
| 0 | Environment inspection | Done (`ENVIRONMENT.md`) |
| 1 | Automated test suite | 21 passed (`screenshots/01_automated_tests.png`) |
| 2 | Docker volumes | Done (`02_docker_volumes.png`) |
| 3 | Submit assignment details | Done (`03_submission_form.png`) |
| 4 | Saved submission record | Done (`04_saved_submission.png`) |
| 5 | Docker images | Done (`05_docker_images.png`) |
| 6 | Containers running | Done (`06_docker_containers.png`; re-verified live on 127.0.0.1:8081) |
| 7 | Jenkins plugins | Done (`07_jenkins_plugins.png`) |
| 8 | Node settings | Done (`08_node_configuration.png`) |
| 9 | Node availability | Done (`09a_agent_offline.png`, `09b_agent_online.png`) |
| 10 | Jenkins dashboard | Done (`10_jenkins_dashboard.png`) |
| 11 | Pipeline job | Done (`11_pipeline_job.png`) |
| 12 | Report receiver | Done (`12_report_receiver.png`, live on port 5001) |
| 13 | SCM-triggered build | Done (build #1; `13_scm_triggered_build.png`) |
| 14 | Report received | Done (builds #1–#5 saved under `reports/`; final re-verification report received as build #6) |
| 15 | Console result | Done (`15_jenkins_console_success.png`; build #6 console shows 21 passed, SUCCESS) |
| 16 | Pipeline artifacts | Done (`16_build_artifacts.png`; six artifacts archived on the latest build) |
| 17 | Docker from PowerShell | Done (`17_docker_powershell.png`) |
| 18 | Container resource usage | Done (`18_docker_stats.png`) |
| 19 | Failed run | Done (build #4 deliberate bad commit; `19_failed_pipeline.png`) |
| 20 | URL validation tests | Done (`20_url_validation_tests.png`, 9 passed) |
| 21 | Final results and artifacts | Done (`21a_final_pipeline_success.png`, `21b_final_build_history.png`; documentation in `documentation/Assignment_03.docx` and `.pdf`) |

## Reused from the laptop

- Python 3.12, Flask 3.1.3, pytest 9.2.0, Git 2.51.2
- Docker Desktop and engine 29.10.1
- `jenkins/jenkins:lts-jdk21` controller image
- `fa23-ai-053-agent-image` (JDK 21) as the agent base
- Windows Credential Manager GitHub login
- Previous assignment / other student's resources preserved untouched

## Files created

`app.py`, `receiver.py`, `send_report.py`, `templates/index.html`, `tests/test_app.py`,
`Jenkinsfile`, `Dockerfile.agent`, `Dockerfile.controller`, `pytest.ini`, `requirements.txt`,
`scripts/generate_report.py`, `scripts/setup_jenkins_docker.ps1`, `scripts/create_jenkins_job.ps1`,
`scripts/shoot.py`, `scripts/build_document.py`, `scripts/url_demo.py`, `scripts/capture.py`,
`jenkins/init.groovy.d/01-bootstrap.groovy`, `jenkins/fa23bai023-pipeline-config.xml`,
`README.md`, `ENVIRONMENT.md`, `PROGRESS.md`, `screenshots/`, `documentation/`

## Services

| Service | Address |
| --- | --- |
| Portal | http://localhost:5000 |
| Receiver | http://localhost:5001/report |
| Jenkins | http://localhost:8081 (127.0.0.1 only) |
| Agent channel | 127.0.0.1:50001 |

Local Jenkins accounts: `admin` (original lab admin), `fa23-bai-023`, and `m usman`
(password set as requested by the owner; not stored in this repository).

## Containers

- `fa23bai023-jenkins` — controller, 2 CPU / 2 GB, 0 executors, `127.0.0.1:8081->8080`
- `fa23bai023-agent` — Linux agent, 1 CPU / 1 GB, label `fa23bai023-agent`, online
- Other running instance `fa23-ai-053-jenkins-controller` / `fa23-ai-053-jenkins-agent` (port 8080) left untouched

## Test results

21 passed, 0 failed. Artifacts: `pytest-results.json`, `test-results.xml`, `pytest-exit-code.txt`, `testreport.json`, `commit_sha.txt`, `pytest-output.txt`.

Final re-verification (2026-12-17): controller and agent recreated on 127.0.0.1:8081 after port 8080 was found busy; job history #1–#5 preserved in `fa23bai023-jenkins-home`, agent online, pipeline build SUCCESS with 21/21 tests and the report receiver stored the new report.

## Errors and resolutions

1. Docker Desktop stopped → started, engine 29.10.1.
2. Debian pip refused `--upgrade pip` (`uninstall-no-record-file`) → removed the upgrade step.
3. Agent JDK 17 failed against Jenkins 2.580 (Java 21) → rebuilt on the JDK 21 base image.
4. Jenkins setup wizard blocked API access → started with `runSetupWizard=false`.
5. Admin login rejected → stale duplicate user record removed, account recreated.
6. `No valid crumb` on REST calls → one web session for crumb and request.
7. `reports\` folder missing broke the first build logs → folders created up front.
8. Port 8080 occupied by another Jenkins running on the shared laptop → this project's controller republished on `127.0.0.1:8081` (agent channel `127.0.0.1:50001`), keeping the named volume, job history and the other Jenkins untouched.

## Next action

All 21 assignment steps are complete and documented. Any further commit pushed to `main` is picked up automatically by the SCM poll on the isolated controller at http://localhost:8081.
