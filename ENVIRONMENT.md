# Environment inspection — DevOps Assignment 03

Inspection date: 2026-12-15 (updated 2026-12-17). Machine: Windows 10 (build 19045), user `abdul`.

## Found on the laptop

| Component | State | Decision |
| --- | --- | --- |
| Python | 3.12.10, pip 26.3.1 | Reused |
| Flask 3.1.3, pytest 9.2.0 | Installed | Reused |
| pytest-json-report, python-docx, pypdf, pillow | Missing | Installed (small, needed for reports and evidence) |
| Git | 2.51.2 + Windows Credential Manager login for GitHub | Reused, no new token typed |
| GitHub account | `Abdullah200401` (scopes: repo, workflow) | Reused for the new repository |
| Docker Desktop | Installed, engine stopped | Started, reused |
| Docker engine | 29.10.1 | Reused |
| `jenkins/jenkins:lts-jdk21` image | Present locally | Reused as controller base |
| `fa23-ai-053-agent-image:latest` (JDK 21, Python 3.13, Git) | Present from the earlier assignment | Reused as agent base, extended with Flask and pytest |
| Jenkins controller/agent (previous assignment) | Containers stopped, volumes present | **Preserved untouched** |
| Ports 5000 / 5001 | Free | Used by the portal and receiver |
| Port 8080 | Held by another Jenkins (`fa23-ai-053-jenkins-controller`) | Left untouched; this project uses 127.0.0.1:8081 (UI) and 127.0.0.1:50001 (agent) |
| Java / Jenkins on Windows | Not installed | Not needed, both run in containers |

## Isolation from the previous assignment

The previous work (`fa23-ai-053-*` containers, volumes, network and image) was left exactly as found.
Everything for this assignment uses the `fa23bai023-` prefix:

- network `fa23bai023-jenkins-net`
- volumes `fa23bai023-jenkins-home`, `fa23bai023-agent-workspace`
- containers `fa23bai023-jenkins`, `fa23bai023-agent`
- images `fa23bai023-jenkins:latest`, `fa23bai023-jenkins-agent:latest`

## Problems found and how they were solved

1. **Docker Desktop was stopped.** Started from
   `C:\Users\abdul\AppData\Local\Programs\DockerDesktop\Docker Desktop.exe`; the engine came up in about a minute.
2. **Agent image used JDK 17.** Jenkins 2.580 runs on Java 21 and the agent failed with
   `UnsupportedClassVersionError`. The agent image was rebuilt on the local JDK 21 base image.
3. **Jenkins setup wizard stayed active.** The controller is started with
   `-Djenkins.install.runSetupWizard=false` and an init Groovy script creates the lab account.
4. **Administrator login was rejected.** A duplicate `users/admin_*` record left an old password hash.
   Removing the stale record and recreating the account fixed it.
5. **REST calls returned "No valid crumb".** A single PowerShell web session now fetches the crumb and
   performs the write request.
6. **Build output folder was missing.** `reports/`, `screenshots/` and `documentation/` are created
   before the first build.
7. **Port 8080 was held by another Jenkins instance (2026-12-17).** `fa23-ai-053-jenkins-controller`
   was running on 8080, so the `fa23bai023-jenkins` container was recreated with host ports
   `127.0.0.1:8081` (UI) and `127.0.0.1:50001` (agent channel). The named volumes keep all Jenkins
   configuration, builds and workspace, and the other Jenkins instance was not touched.
