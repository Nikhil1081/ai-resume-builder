import pytest

from functions.main import app
from functions.resume_templates import get_resume_templates


@pytest.fixture
def firebase_client(monkeypatch):
    app.config["TESTING"] = True
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    with app.test_client() as client:
        yield client


def test_firebase_function_serves_full_template_catalog(firebase_client):
    response = firebase_client.get("/api/resume-templates")

    assert response.status_code == 200
    assert response.json["total"] == len(get_resume_templates())
    assert response.json["total"] > 100


def test_firebase_function_generates_resume_for_selected_template(firebase_client):
    response = firebase_client.post(
        "/api/generate-resume",
        json={
            "name": "Test User",
            "targetRole": "NLP Engineer",
            "templateId": "nlp-engineer",
            "skills": "Python, NLP",
            "education": "Computer Science",
            "experience": "Intern",
            "projects": "Text classifier",
        },
    )

    assert response.status_code == 200
    assert response.json["success"] is True
    assert response.json["template"]["id"] == "nlp-engineer"


def test_firebase_function_pdf_uses_selected_template(firebase_client):
    response = firebase_client.post(
        "/api/download-pdf",
        json={
            "resumeData": {"summary": "Test summary"},
            "personalInfo": {"name": "Test User"},
            "templateId": "nlp-engineer",
        },
    )

    assert response.status_code == 200
    assert response.content_type == "application/pdf"
    assert response.data.startswith(b"%PDF")
