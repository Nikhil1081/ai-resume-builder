import json
import os
from io import BytesIO

import requests
from firebase_functions import https_fn
from flask import Flask, jsonify, request, send_file
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

if __package__:
    from .resume_templates import get_resume_template, get_resume_templates
else:
    from resume_templates import get_resume_template, get_resume_templates


app = Flask(__name__)
GROK_API_URL = "https://api.x.ai/v1/chat/completions"


@app.get("/api/resume-templates")
def list_resume_templates():
    templates = get_resume_templates()
    return jsonify({"templates": templates, "total": len(templates)})


@app.post("/api/generate-resume")
def generate_resume():
    data = request.get_json(silent=True) or {}
    template = get_resume_template(data.get("templateId", "classic"))
    if template is None:
        return jsonify({"success": False, "error": "Resume template not found."}), 400

    name = data.get("name", "")
    email = data.get("email", "")
    phone = data.get("phone", "")
    skills = data.get("skills", "")
    education = data.get("education", "")
    experience = data.get("experience", "")
    projects = data.get("projects", "")
    target_role = data.get("targetRole", "")
    prompt = f"""Generate a professional, tailored resume content for the following student:

Name: {name}
Email: {email}
Phone: {phone}
Target Role: {target_role}
Resume template: {template['name']} ({template['category']})
Prioritize these sections in order: {', '.join(template['sections'])}

Skills: {skills}
Education: {education}
Experience: {experience}
Projects: {projects}

Create a compelling, ATS-friendly resume that highlights the most relevant information.
Return only JSON with summary, skills, experience, education, and projects fields."""

    try:
        resume_data = _generate_with_grok(
            prompt,
            "You are an expert resume writer and career counselor.",
            1500,
        )
        if resume_data is None:
            resume_data = {
                "summary": f"Motivated candidate with strong background in {skills}. "
                f"Seeking {target_role} position to apply relevant skills.",
                "skills": [skill.strip() for skill in skills.split(",") if skill.strip()],
                "experience": [{
                    "title": "Experience",
                    "company": "",
                    "duration": "",
                    "description": experience,
                }] if experience else [],
                "education": [{
                    "degree": education,
                    "institution": "",
                    "year": "",
                    "details": "",
                }] if education else [],
                "projects": [{
                    "name": "Projects",
                    "description": projects,
                    "technologies": skills,
                }] if projects else [],
            }
    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 500

    return jsonify({
        "success": True,
        "resume": resume_data,
        "personalInfo": {"name": name, "email": email, "phone": phone},
        "template": template,
    })


@app.post("/api/generate-cover-letter")
def generate_cover_letter():
    data = request.get_json(silent=True) or {}
    name = data.get("name", "")
    target_role = data.get("targetRole", "")
    company = data.get("company", "")
    skills = data.get("skills", "")
    experience = data.get("experience", "")
    prompt = f"""Write a concise, professional cover letter for:
Applicant: {name}
Target Role: {target_role}
Company: {company}
Skills: {skills}
Experience: {experience}"""

    try:
        cover_letter = _generate_with_grok(
            prompt,
            "You are an expert career counselor who writes compelling cover letters.",
            800,
            json_response=False,
        )
        if cover_letter is None:
            cover_letter = (
                f"Dear Hiring Manager,\n\nI am writing to express my interest in the "
                f"{target_role} position at {company}. My skills include {skills}.\n\n"
                f"{experience}\n\nSincerely,\n{name}"
            )
    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 500

    return jsonify({"success": True, "coverLetter": cover_letter})


@app.post("/api/download-pdf")
def download_pdf():
    data = request.get_json(silent=True) or {}
    template = get_resume_template(data.get("templateId", "classic"))
    if template is None:
        return jsonify({"success": False, "error": "Resume template not found."}), 400

    resume_data = data.get("resumeData", {})
    personal_info = data.get("personalInfo", {})
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=24,
        textColor=colors.HexColor("#2c3e50"),
        spaceAfter=6,
        alignment=1,
    )
    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor(template["accent"]),
        spaceAfter=12,
        spaceBefore=12,
    )
    elements = [
        Paragraph(personal_info.get("name", "N/A"), title_style),
        Paragraph(
            f"{personal_info.get('email', '')} | {personal_info.get('phone', '')}",
            styles["Normal"],
        ),
        Spacer(1, 0.2 * inch),
    ]
    for section in template["sections"]:
        _append_resume_section(elements, section, resume_data, heading_style, styles)

    try:
        doc.build(elements)
    except (TypeError, ValueError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name="resume.pdf",
        mimetype="application/pdf",
    )


def _generate_with_grok(prompt, system_prompt, max_tokens, json_response=True):
    api_key = os.getenv("XAI_API_KEY")
    if not api_key:
        return None

    response = requests.post(
        GROK_API_URL,
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": "grok-beta",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.7,
            "max_tokens": max_tokens,
        },
        timeout=45,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    if not json_response:
        return content

    start = content.find("{")
    end = content.rfind("}") + 1
    if start < 0 or end <= start:
        raise ValueError("The AI response did not contain valid JSON.")
    return json.loads(content[start:end])


def _append_resume_section(elements, section, resume_data, heading_style, styles):
    if section == "summary" and resume_data.get("summary"):
        elements.append(Paragraph("PROFESSIONAL SUMMARY", heading_style))
        elements.append(Paragraph(resume_data["summary"], styles["Normal"]))
        elements.append(Spacer(1, 0.15 * inch))
    elif section == "skills" and resume_data.get("skills"):
        elements.append(Paragraph("SKILLS", heading_style))
        elements.append(Paragraph(" • ".join(resume_data["skills"][:10]), styles["Normal"]))
        elements.append(Spacer(1, 0.15 * inch))
    elif section == "experience" and resume_data.get("experience"):
        elements.append(Paragraph("EXPERIENCE", heading_style))
        for item in resume_data["experience"][:3]:
            elements.append(Paragraph(
                f"<b>{item.get('title', '')}</b> - {item.get('company', '')}",
                styles["Normal"],
            ))
            elements.append(Paragraph(item.get("duration", ""), styles["Normal"]))
            elements.append(Paragraph(item.get("description", ""), styles["Normal"]))
            elements.append(Spacer(1, 0.1 * inch))
    elif section == "education" and resume_data.get("education"):
        elements.append(Paragraph("EDUCATION", heading_style))
        for item in resume_data["education"][:2]:
            elements.append(Paragraph(
                f"<b>{item.get('degree', '')}</b> - {item.get('institution', '')} "
                f"({item.get('year', '')})",
                styles["Normal"],
            ))
            if item.get("details"):
                elements.append(Paragraph(item["details"], styles["Normal"]))
            elements.append(Spacer(1, 0.1 * inch))
    elif section == "projects" and resume_data.get("projects"):
        elements.append(Paragraph("PROJECTS", heading_style))
        for item in resume_data["projects"][:3]:
            elements.append(Paragraph(f"<b>{item.get('name', '')}</b>", styles["Normal"]))
            elements.append(Paragraph(item.get("description", ""), styles["Normal"]))
            elements.append(Paragraph(
                f"<i>Technologies: {item.get('technologies', '')}</i>",
                styles["Normal"],
            ))
            elements.append(Spacer(1, 0.1 * inch))


@https_fn.on_request(region="us-central1")
def ai_resume_builder_api(req: https_fn.Request) -> https_fn.Response:
    with app.request_context(req.environ):
        return app.full_dispatch_request()
