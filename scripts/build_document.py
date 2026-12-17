"""Build documentation/Assignment_03.docx from the captured screenshots.

Run: python scripts/build_document.py
"""

import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(BASE, "screenshots")
OUT = os.path.join(BASE, "documentation", "Assignment_03.docx")

ACCENT = RGBColor(0x1F, 0x3B, 0x63)
GREY = RGBColor(0x55, 0x55, 0x55)

STEPS = [
    (
        "Run the automated test suite",
        "The 21 tests in tests/test_app.py were executed with pytest from the project folder. "
        "Every test reported PASSED and the run ended with 21 passed, which is the suite that "
        "the Jenkins pipeline runs again on the build agent.",
        [("01_automated_tests.png", 16.6)],
    ),
    (
        "Verify Docker volumes",
        "Docker Desktop Volumes view with the two named volumes used by this assignment: "
        "fa23bai023-jenkins-home keeps the Jenkins configuration and jobs, and "
        "fa23bai023-agent-workspace keeps the agent workspace, so both survive container restarts.",
        [("02_docker_volumes.png", 16.6)],
    ),
    (
        "Enter the assignment submission details",
        "The Flask submission portal running on http://localhost:5000, filled in with the student "
        "name, registration number, assignment title and the GitHub URL of this project.",
        [("03_submission_form.png", 16.6)],
    ),
    (
        "Verify the saved submission record",
        "The Saved Submissions table after the form was submitted. The new row shows Muhammad Usman, "
        "FA23-BAI-023, the assignment title, the repository URL and the timestamp written to submissions.json.",
        [("04_saved_submission.png", 16.6)],
    ),
    (
        "Check the available Docker images",
        "Docker Desktop Images view with fa23bai023-jenkins:latest and fa23bai023-jenkins-agent:latest, "
        "built locally from Dockerfile.controller and Dockerfile.agent. The jenkins/jenkins:lts-jdk21 "
        "image was already on the laptop and is reused as the controller base.",
        [("05_docker_images.png", 16.6)],
    ),
    (
        "Confirm the Docker containers are running",
        "Docker Desktop Containers view captured during the first run, when port 8080 was free on the laptop: "
        "fa23bai023-jenkins runs the controller and fa23bai023-agent runs the Linux build agent that executes "
        "the pipeline stages. Another Jenkins instance later occupied 8080 on the shared laptop, so the same "
        "containers and named volumes were re-published on 127.0.0.1:8081 (UI) and 127.0.0.1:50001 (agent), "
        "leaving the other instance untouched.",
        [("06_docker_containers.png", 16.6)],
    ),
    (
        "Install Jenkins plugins",
        "The installed plugin list in Jenkins. It includes the Git, Pipeline, JUnit, Credentials and "
        "Matrix Authorization plugins that the Jenkinsfile needs, together with the plugins that ship "
        "with the controller image.",
        [("07_jenkins_plugins.png", 16.6)],
    ),
    (
        "Review the Jenkins node settings",
        "The configuration page of the fa23bai023-agent node: one executor, the label fa23bai023-agent "
        "that the Jenkinsfile targets, and the remote root directory used by the agent container.",
        [("08_node_configuration.png", 16.6)],
    ),
    (
        "Verify Jenkins node availability",
        "The same node page captured twice. The first view reports the agent as offline while its "
        "container is stopped; the second view shows it online with a free executor after the container "
        "reconnected with the stored secret.",
        [("09a_agent_offline.png", 16.6), ("09b_agent_online.png", 16.6)],
    ),
    (
        "Open the Jenkins dashboard",
        "The Jenkins dashboard after signing in as the administrator, with the assignment pipeline job "
        "listed and the agent available for builds.",
        [("10_jenkins_dashboard.png", 16.6)],
    ),
    (
        "Review the assignment pipeline job",
        "The FA23-BAI-023-DevOps-Assignment-03 job page: its description, the GitHub repository used for "
        "SCM polling, the build history and the archived artifacts of the last successful build.",
        [("11_pipeline_job.png", 16.6)],
    ),
    (
        "Implement and start the report receiver",
        "receiver.py started in a terminal. The Flask app listens on port 5001 for POST /report, stores "
        "each payload under reports/ and answers the health check used before every pipeline run.",
        [("12_report_receiver.png", 16.6)],
    ),
    (
        "Check the source-control-triggered build",
        "Build #1 was started by an SCM change, not by hand. The page records the Git revision "
        "700bc74 from the GitHub repository and the SUCCESS result of the run.",
        [("13_scm_triggered_build.png", 16.6)],
    ),
    (
        "Verify that the test report is received",
        "The receiver terminal after the pipeline ran: NEW TEST REPORT RECEIVED with the project name, "
        "build status, commit SHA, build number, the 21 test totals and the path of the saved "
        "testreport.json. A failed run posts the same summary with status FAILURE.",
        [("14_report_received.png", 16.6)],
    ),
    (
        "Review the Jenkins console result",
        "The console output of the successful build. All eight stages ran on fa23bai023-agent, pytest "
        "reported 21 passed, and the run ended with Finished: SUCCESS.",
        [("15_jenkins_console_success.png", 16.6)],
    ),
    (
        "Verify the generated pipeline artifacts",
        "The archived artifacts of the build: pytest-results.json, test-results.xml, pytest-exit-code.txt, "
        "testreport.json, commit_sha.txt and pytest-output.txt, all downloadable from the build page.",
        [("16_build_artifacts.png", 16.6)],
    ),
    (
        "Inspect Docker services from PowerShell",
        "Docker inspected from PowerShell with the fa23bai023 filter: both containers with their image, "
        "status and published ports, both locally built images, the two volumes and the bridge network "
        "that connects the controller and the agent.",
        [("17_docker_powershell.png", 16.6)],
    ),
    (
        "Monitor container resource usage",
        "docker stats --no-stream for the two containers, showing CPU percentage, memory usage against "
        "the 2 GB controller limit and the 1 GB agent limit, memory percentage, network I/O, block I/O "
        "and process counts.",
        [("18_docker_stats.png", 16.6)],
    ),
    (
        "Review the pipeline run status",
        "Build #4 is a deliberately failed run and is shown as a troubleshooting checkpoint, not as a "
        "success. A commit that accepted only https URLs broke two URL tests, so pytest reported "
        "2 failed and 19 passed, the JUnit publisher recorded the failures and Jenkins marked the build "
        "FAILURE. The same report reached the receiver with status FAILURE.",
        [("19_failed_pipeline.png", 16.6)],
    ),
    (
        "Validate URL handling and automated tests",
        "The validator in app.py applied to ten example URLs: http and https links with a path or a port "
        "are accepted, while a missing scheme, ftp, javascript, a missing host and an invalid host are "
        "rejected with a message. The URL tests then run on their own and report 9 passed.",
        [("20_url_validation_tests.png", 16.6)],
    ),
    (
        "Review the final pipeline results and artifacts",
        "Build #5 after the fix: started by an SCM change, 21 tests, no failures and SUCCESS, with the "
        "same six artifacts archived. The job page below shows the build history from #1 to #5: green "
        "runs #1, #3 and #5, the failed runs #2 and #4, and the test result trend. Build #2 failed "
        "because Jenkins was restarted in the middle of the run; build #4 failed on the deliberate bad "
        "commit, and #5 is the recovery. On 2026-12-17 the controller was re-published on 127.0.0.1:8081 "
        "next to another Jenkins running on 8080, the build agent came online, and a fresh pipeline run "
        "again finished SUCCESS with 21 tests passed and the report delivered to the receiver.",
        [("21a_final_pipeline_success.png", 14.2), ("21b_final_build_history.png", 14.2)],
    ),
]


def set_margins(section):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)
    run.font.size = Pt(9)
    run.font.color.rgb = GREY


def cover(doc):
    for _ in range(3):
        doc.add_paragraph()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("ASSIGNMENT 03")
    run.bold = True
    run.font.size = Pt(40)
    run.font.color.rgb = ACCENT

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = sub.add_run("DevOps")
    run.font.size = Pt(18)
    run.font.color.rgb = GREY
    sub.paragraph_format.space_after = Pt(48)

    for label, value, size, bold in (
        ("Submitted By", None, 12, False),
        (None, "Muhammad Usman", 24, True),
        (None, "FA23-BAI-023", 16, False),
        ("Submitted to", None, 12, False),
        (None, "Sir Babar Shahzad", 18, True),
    ):
        para = doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_before = Pt(10)
        if label:
            run = para.add_run(label)
            run.font.size = Pt(size)
            run.font.color.rgb = GREY
        else:
            run = para.add_run(value)
            run.font.size = Pt(size)
            run.bold = bold
            if bold and size > 20:
                run.font.color.rgb = ACCENT

    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(60)
    run = para.add_run("December 2026")
    run.font.size = Pt(11)
    run.font.color.rgb = GREY


def step_heading(doc, number, title):
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(0)
    para.paragraph_format.space_after = Pt(6)
    run = para.add_run("Step %d: %s" % (number, title))
    run.bold = True
    run.font.size = Pt(16)
    run.font.color.rgb = ACCENT
    para.style = doc.styles["Heading 1"]


def step_body(doc, text):
    para = doc.add_paragraph()
    para.paragraph_format.space_after = Pt(8)
    run = para.add_run(text)
    run.font.size = Pt(11)


def add_picture(doc, filename, width_cm):
    path = os.path.join(SHOTS, filename)
    with Image.open(path) as img:
        w, h = img.size
    height_cm = width_cm * h / w
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(2)
    para.paragraph_format.space_after = Pt(8)
    para.add_run().add_picture(path, width=Cm(width_cm), height=Cm(height_cm))


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)

    heading = doc.styles["Heading 1"]
    heading.font.name = "Calibri"
    heading.font.size = Pt(16)
    heading.font.bold = True
    heading.font.color.rgb = ACCENT
    heading.paragraph_format.space_before = Pt(0)
    heading.paragraph_format.space_after = Pt(6)

    section = doc.sections[0]
    set_margins(section)
    add_page_number(section.footer.paragraphs[0])

    cover(doc)

    for index, (title, text, images) in enumerate(STEPS, start=1):
        doc.add_page_break()
        step_heading(doc, index, title)
        step_body(doc, text)
        for filename, width in images:
            add_picture(doc, filename, width)

    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
