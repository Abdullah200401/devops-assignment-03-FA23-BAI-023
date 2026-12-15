"""Automated tests for the Assignment Submission Portal (21 test cases)."""

import importlib

import pytest

import app as app_module


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """Fresh Flask test client with an isolated submission file."""
    monkeypatch.setenv("SUBMISSIONS_FILE", str(tmp_path / "submissions.json"))
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    app_module.app.config.update(TESTING=True)
    return app_module.app.test_client()


@pytest.fixture()
def store(tmp_path, monkeypatch):
    monkeypatch.setenv("SUBMISSIONS_FILE", str(tmp_path / "submissions.json"))
    return tmp_path / "submissions.json"


VALID_FORM = {
    "student_name": "Muhammad Usman",
    "registration_number": "FA23-BAI-023",
    "assignment_title": "DevOps Assignment 03",
    "submission_url": "https://github.com/abdullah/Assignment_03",
}


# ---------------------------------------------------------------- URL checks
def test_valid_https_url_accepted():
    assert app_module.validate_url("https://github.com/student/repo") is None


def test_valid_http_url_accepted():
    assert app_module.validate_url("http://example.com/assignment") is None


def test_valid_url_with_path_accepted():
    assert app_module.validate_url("https://github.com/student/repo/tree/main") is None


def test_valid_url_with_port_accepted():
    assert app_module.validate_url("http://localhost:8080/job/assignment") is None


def test_url_without_scheme_rejected():
    assert app_module.validate_url("github.com/student/repo") is not None


def test_ftp_scheme_rejected():
    assert app_module.validate_url("ftp://example.com/file.zip") is not None


def test_javascript_scheme_rejected():
    assert app_module.validate_url("javascript:alert(1)") is not None


def test_url_without_hostname_rejected():
    assert app_module.validate_url("https:///missing-host") is not None


def test_empty_url_rejected():
    assert app_module.validate_url("") is not None


def test_whitespace_only_url_rejected():
    assert app_module.validate_url("    ") is not None


def test_url_with_spaces_rejected():
    assert app_module.validate_url("https://example.com/my assignment") is not None


def test_hostname_without_dot_rejected():
    assert app_module.validate_url("https://invalidsite") is not None


# --------------------------------------------------------- required fields
def test_missing_student_name_rejected():
    data = dict(VALID_FORM, student_name="")
    assert "student_name" in app_module.validate_submission(data)


def test_missing_registration_number_rejected():
    data = dict(VALID_FORM, registration_number="")
    assert "registration_number" in app_module.validate_submission(data)


def test_missing_assignment_title_rejected():
    data = dict(VALID_FORM, assignment_title="   ")
    assert "assignment_title" in app_module.validate_submission(data)


def test_all_fields_missing_reports_every_error():
    errors = app_module.validate_submission({})
    assert set(errors) == {
        "student_name",
        "registration_number",
        "assignment_title",
        "submission_url",
    }


# ------------------------------------------------------------- form submit
def test_valid_form_submission_saved(client, store):
    response = client.post("/submit", data=VALID_FORM, follow_redirects=True)
    assert response.status_code == 200
    saved = app_module.load_submissions(str(store))
    assert len(saved) == 1
    assert saved[0]["student_name"] == "Muhammad Usman"
    assert saved[0]["registration_number"] == "FA23-BAI-023"


def test_invalid_form_submission_not_saved(client, store):
    response = client.post("/submit", data=dict(VALID_FORM, submission_url="not-a-url"))
    assert response.status_code == 400
    assert app_module.load_submissions(str(store)) == []


def test_submission_persists_after_restart(client, store):
    client.post("/submit", data=VALID_FORM)
    reloaded = importlib.reload(app_module)
    assert len(reloaded.load_submissions(str(store))) == 1


def test_saved_submission_displayed_in_table(client):
    client.post("/submit", data=VALID_FORM)
    page = client.get("/")
    body = page.get_data(as_text=True)
    assert "Muhammad Usman" in body
    assert "FA23-BAI-023" in body
    assert "DevOps Assignment 03" in body


def test_submission_timestamp_recorded(client, store):
    client.post("/submit", data=VALID_FORM)
    saved = app_module.load_submissions(str(store))
    assert saved[0]["timestamp"]
    assert len(saved[0]["timestamp"]) >= 19
