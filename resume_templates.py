import re


_GENERAL_TEMPLATES = [
    ("classic", "Classic ATS", ["summary", "skills", "experience", "projects", "education"], "#243b53"),
    ("modern", "Modern Minimal", ["summary", "skills", "experience", "education", "projects"], "#276678"),
    ("tech", "Tech Focus", ["summary", "skills", "projects", "experience", "education"], "#2866a6"),
    ("executive", "Executive", ["summary", "experience", "skills", "education", "projects"], "#5b4b8a"),
    ("impact", "Impact Metrics", ["summary", "experience", "projects", "skills", "education"], "#177e89"),
    ("portfolio", "Portfolio", ["summary", "projects", "experience", "skills", "education"], "#ad5c2f"),
    ("student", "Student Starter", ["summary", "education", "projects", "skills", "experience"], "#367a63"),
    ("consulting", "Consulting", ["summary", "experience", "skills", "projects", "education"], "#3f5b87"),
    ("finance", "Finance", ["summary", "skills", "experience", "education", "projects"], "#23607a"),
    ("marketing", "Marketing", ["summary", "experience", "projects", "skills", "education"], "#a93f67"),
    ("sales", "Sales", ["summary", "experience", "skills", "projects", "education"], "#36846d"),
    ("healthcare", "Healthcare", ["summary", "skills", "experience", "education", "projects"], "#32758a"),
    ("operations", "Operations", ["summary", "experience", "skills", "projects", "education"], "#7a613a"),
    ("research", "Research", ["summary", "skills", "projects", "experience", "education"], "#5a6780"),
    ("product", "Product", ["summary", "experience", "projects", "skills", "education"], "#4e6b9b"),
    ("ops-minimal", "OPS Minimal", ["summary", "skills", "experience", "education"], "#363f4b"),
]

_ROLE_TEMPLATE_GROUPS = [
    (
        "Technology",
        "#2866a6",
        ["Software Engineer", "Frontend Developer", "Backend Developer", "Full-Stack Developer", "Mobile App Developer", "DevOps Engineer", "Cloud Architect", "Cybersecurity Analyst", "QA Engineer", "IT Support Specialist"],
        ["summary", "skills", "experience", "projects", "education"],
    ),
    (
        "Data and AI",
        "#5b4b8a",
        ["Data Analyst", "Data Scientist", "Machine Learning Engineer", "AI Researcher", "BI Developer", "Data Engineer", "Analytics Engineer", "NLP Engineer", "Computer Vision Engineer", "Database Administrator"],
        ["summary", "skills", "projects", "experience", "education"],
    ),
    (
        "Finance",
        "#23607a",
        ["Financial Analyst", "Investment Banker", "Accountant", "Auditor", "Risk Analyst", "Financial Planner", "Tax Associate", "Credit Analyst", "Controller", "Actuary"],
        ["summary", "skills", "experience", "education", "projects"],
    ),
    (
        "Marketing and Communications",
        "#a93f67",
        ["Marketing Manager", "Content Strategist", "SEO Specialist", "Social Media Manager", "Brand Manager", "PPC Specialist", "Public Relations Specialist", "Communications Manager", "Market Researcher", "Email Marketing Specialist"],
        ["summary", "experience", "projects", "skills", "education"],
    ),
    (
        "Sales and Customer Success",
        "#36846d",
        ["Account Executive", "Sales Development Representative", "Sales Manager", "Customer Success Manager", "Account Manager", "Business Development Representative", "Solutions Consultant", "Customer Support Specialist", "Sales Operations Analyst", "Partnerships Manager"],
        ["summary", "experience", "skills", "projects", "education"],
    ),
    (
        "Healthcare",
        "#32758a",
        ["Registered Nurse", "Physician Assistant", "Medical Assistant", "Physical Therapist", "Clinical Research Coordinator", "Pharmacist", "Healthcare Administrator", "Medical Laboratory Scientist", "Occupational Therapist", "Public Health Analyst"],
        ["summary", "skills", "experience", "education", "projects"],
    ),
    (
        "Engineering and Construction",
        "#177e89",
        ["Mechanical Engineer", "Electrical Engineer", "Civil Engineer", "Chemical Engineer", "Structural Engineer", "Manufacturing Engineer", "Quality Engineer", "Environmental Engineer", "Construction Project Manager", "Industrial Engineer"],
        ["summary", "skills", "experience", "projects", "education"],
    ),
    (
        "Product and Design",
        "#4e6b9b",
        ["Product Manager", "Product Owner", "UX Designer", "UI Designer", "UX Researcher", "Graphic Designer", "Product Designer", "Interaction Designer", "Design Manager", "Business Analyst"],
        ["summary", "projects", "experience", "skills", "education"],
    ),
    (
        "Education and Research",
        "#5a6780",
        ["Teacher", "Instructional Designer", "University Lecturer", "Academic Researcher", "Research Assistant", "School Counselor", "Curriculum Developer", "Librarian", "Laboratory Technician", "Education Program Manager"],
        ["summary", "education", "experience", "projects", "skills"],
    ),
    (
        "Operations and Supply Chain",
        "#7a613a",
        ["Operations Manager", "Supply Chain Analyst", "Logistics Coordinator", "Procurement Specialist", "Project Manager", "Program Manager", "Process Improvement Analyst", "Warehouse Manager", "Demand Planner", "Business Operations Analyst"],
        ["summary", "experience", "skills", "projects", "education"],
    ),
    (
        "People, Legal and Administration",
        "#3f5b87",
        ["Human Resources Generalist", "Talent Acquisition Specialist", "Recruiter", "Training Manager", "Compensation Analyst", "Employment Lawyer", "Paralegal", "Office Manager", "Executive Assistant", "Employee Relations Specialist"],
        ["summary", "experience", "skills", "education", "projects"],
    ),
    (
        "Creative and Media",
        "#ad5c2f",
        ["Copywriter", "Video Editor", "Photographer", "Art Director", "Animator", "Journalist", "Technical Writer", "Motion Graphics Designer", "Podcast Producer", "Content Creator"],
        ["summary", "projects", "experience", "skills", "education"],
    ),
]


RESUME_TEMPLATES = [
    {
        "id": template_id,
        "name": name,
        "category": "General",
        "sections": sections,
        "accent": accent,
        "description": f"ATS-friendly section order using the {name.lower()} format.",
    }
    for template_id, name, sections, accent in _GENERAL_TEMPLATES
]

for category, accent, roles, sections in _ROLE_TEMPLATE_GROUPS:
    for role in roles:
        template_id = re.sub(r"[^a-z0-9]+", "-", role.lower()).strip("-")
        RESUME_TEMPLATES.append({
            "id": template_id,
            "name": role,
            "category": category,
            "sections": sections,
            "accent": accent,
            "description": f"ATS-friendly section order tailored to {role.lower()} applications.",
        })


def get_resume_templates():
    return RESUME_TEMPLATES


def get_resume_template(template_id):
    return next(
        (template for template in RESUME_TEMPLATES if template["id"] == template_id),
        None,
    )
