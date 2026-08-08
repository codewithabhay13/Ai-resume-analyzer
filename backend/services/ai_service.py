import json
import re
import requests
from config import Config

# Common Tech Skill Database for Fallback Rule Engine
TECH_SKILLS_DB = [
    "Java", "Spring Boot", "Python", "React", "Node.js", "Express.js", "Express",
    "MongoDB", "SQL", "MySQL", "PostgreSQL", "REST APIs", "REST API", "Git", "GitHub",
    "Docker", "Kubernetes", "C++", "C#", "HTML", "CSS", "JavaScript", "TypeScript",
    "Redux", "AWS", "Azure", "GCP", "Linux", "Microservices", "Flask", "FastAPI",
    "Django", "Tailwind CSS", "Bootstrap", "GraphQL", "Jenkins", "CI/CD", "JUnit",
    "Maven", "Gradle", "Hibernate", "JPA"
]

def clean_json_string(text: str) -> str:
    """Strip markdown backticks from AI string response."""
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def analyze_resume_with_ai(resume_text: str) -> dict:
    """Analyze resume text using Gemini API or fallback rule engine."""
    if Config.AI_API_KEY:
        try:
            prompt = f"""
You are an expert ATS (Applicant Tracking System) resume analyzer. Analyze the following resume text and return structured JSON ONLY. Do not include markdown formatting outside the JSON block.

JSON Schema:
{{
  "name": "Candidate Name",
  "skills": ["Skill 1", "Skill 2"],
  "education": ["Degree/University"],
  "experience": ["Role/Company"],
  "projects": ["Project Name/Description"],
  "strengths": ["Strength 1", "Strength 2"],
  "summary": "Short professional summary"
}}

Resume Text:
{resume_text}
"""
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{Config.AI_MODEL}:generateContent?key={Config.AI_API_KEY}"
            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            headers = {"Content-Type": "application/json"}
            
            resp = requests.post(url, json=payload, headers=headers, timeout=10)
            if resp.status_code == 200:
                result = resp.json()
                ai_text = result["candidates"][0]["content"]["parts"][0]["text"]
                cleaned = clean_json_string(ai_text)
                return json.loads(cleaned)
        except Exception as e:
            print(f"Gemini API analysis notice ({e}). Using intelligent fallback engine.")

    # --- Intelligent Fallback Engine ---
    return _fallback_analyze_resume(resume_text)


def match_resume_with_job_ai(resume_text: str, job_description: str, parsed_profile: dict = None) -> dict:
    """Compare resume text with job description using Gemini API or fallback rule engine."""
    if Config.AI_API_KEY:
        try:
            prompt = f"""
You are an expert hiring manager and AI career coach. Compare the following resume with the job description. Return JSON ONLY.

JSON Schema:
{{
  "matchScore": 78,
  "matchedSkills": ["Skill 1", "Skill 2"],
  "missingSkills": ["Skill 3", "Skill 4"],
  "strengths": ["Key candidate strength relevant to job"],
  "improvements": ["Actionable recommendation 1 (do not invent fake experience)", "Actionable recommendation 2"],
  "recommendation": "Overall candidate evaluation",
  "roadmap": [
    "1. Learn Missing Skill 1",
    "2. Learn Missing Skill 2",
    "3. Practice hands-on project"
  ]
}}

Resume Text:
{resume_text}

Job Description:
{job_description}
"""
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{Config.AI_MODEL}:generateContent?key={Config.AI_API_KEY}"
            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            headers = {"Content-Type": "application/json"}
            
            resp = requests.post(url, json=payload, headers=headers, timeout=12)
            if resp.status_code == 200:
                result = resp.json()
                ai_text = result["candidates"][0]["content"]["parts"][0]["text"]
                cleaned = clean_json_string(ai_text)
                return json.loads(cleaned)
        except Exception as e:
            print(f"Gemini API match notice ({e}). Using intelligent fallback engine.")

    # --- Intelligent Fallback Engine ---
    return _fallback_match_job(resume_text, job_description, parsed_profile)


def _fallback_analyze_resume(resume_text: str) -> dict:
    """Intelligent rule-based parser for resume analysis when AI API key is unavailable."""
    found_skills = []
    resume_upper = resume_text.upper()
    
    for skill in TECH_SKILLS_DB:
        pattern = r'\b' + re.escape(skill.upper()) + r'\b'
        if re.search(pattern, resume_upper):
            if skill not in found_skills:
                found_skills.append(skill)
    
    lines = [l.strip() for l in resume_text.split('\n') if l.strip()]
    name = "Candidate"
    if lines:
        first_line = lines[0]
        if len(first_line.split()) <= 4 and not any(kw in first_line.lower() for kw in ['resume', 'curriculum', 'page', 'email', 'phone']):
            name = first_line

    education = []
    edu_keywords = ['b.tech', 'bachelor', 'master', 'degree', 'university', 'college', 'bs', 'ms', 'b.e.', 'computer science']
    for line in lines:
        if any(kw in line.lower() for kw in edu_keywords):
            education.append(line)
            if len(education) >= 2:
                break

    experience = []
    projects = []
    for line in lines:
        if any(kw in line.lower() for kw in ['intern', 'developer', 'engineer', 'analyst', 'lead']):
            experience.append(line)
        if any(kw in line.lower() for kw in ['project', 'app', 'system', 'built', 'created', 'developed']):
            projects.append(line)

    strengths = []
    if found_skills:
        strengths.append(f"Demonstrates practical knowledge in core skills: {', '.join(found_skills[:4])}")
    if education:
        strengths.append("Solid technical background with relevant academic qualification.")
    if len(strengths) == 0:
        strengths.append("Good foundational background presenting technical capabilities.")

    summary = f"{name} is a technical professional skilled in {', '.join(found_skills[:3]) if found_skills else 'software development'}."

    return {
        "name": name,
        "skills": found_skills if found_skills else ["Problem Solving", "Software Engineering"],
        "education": education[:2] if education else ["Technical Degree"],
        "experience": experience[:2] if experience else ["Software Engineering Background"],
        "projects": projects[:3] if projects else ["Technical Projects"],
        "strengths": strengths,
        "summary": summary
    }


def _fallback_match_job(resume_text: str, job_description: str, parsed_profile: any = None) -> dict:
    """Intelligent match engine comparing resume skills against job description."""
    if not parsed_profile:
        parsed_profile = _fallback_analyze_resume(resume_text)
    elif hasattr(parsed_profile, "model_dump"):
        parsed_profile = parsed_profile.model_dump()
    elif hasattr(parsed_profile, "dict"):
        parsed_profile = parsed_profile.dict()
    elif not isinstance(parsed_profile, dict):
        try:
            parsed_profile = dict(parsed_profile)
        except Exception:
            parsed_profile = _fallback_analyze_resume(resume_text)

    resume_skills = set(parsed_profile.get("skills", []))
    
    # Extract skills from job description
    job_upper = job_description.upper()
    job_skills = set()
    for skill in TECH_SKILLS_DB:
        pattern = r'\b' + re.escape(skill.upper()) + r'\b'
        if re.search(pattern, job_upper):
            job_skills.add(skill)

    matched_skills = []
    missing_skills = []

    for j_skill in job_skills:
        j_lower = j_skill.lower()
        has_match = any(
            j_lower in r_skill.lower() or r_skill.lower() in j_lower 
            for r_skill in resume_skills
        )
        if has_match:
            matched_skills.append(j_skill)
        else:
            missing_skills.append(j_skill)

    if not job_skills:
        matched_skills = list(resume_skills)[:3]
        missing_skills = ["Domain Knowledge", "Specific Framework Requirements"]

    total_required = max(len(matched_skills) + len(missing_skills), 1)
    match_score = int((len(matched_skills) / total_required) * 100)
    if match_score == 0 and matched_skills:
        match_score = 50
    match_score = min(max(match_score, 40 if matched_skills else 25), 95)

    improvements = []
    for skill in missing_skills:
        improvements.append(f"Add {skill} projects or practical experience to your resume.")
        if len(improvements) >= 3:
            break
    if not improvements:
        improvements.append("Highlight specific quantifiable outcomes for your existing project experience.")
        improvements.append("Include links to public GitHub repositories or live project demos.")

    if match_score >= 80:
        recommendation = "Excellent candidate alignment. Your skill set closely matches the primary job requirements."
    elif match_score >= 50:
        recommendation = "Good match. Acquiring or highlighting the missing framework skills will significantly increase shortlisting odds."
    else:
        recommendation = "Moderate match. Focus on learning the essential missing skills and updating your resume project sections."

    roadmap = []
    step_num = 1
    for skill in missing_skills[:4]:
        roadmap.append(f"{step_num}. Learn {skill} core concepts and best practices")
        step_num += 1
    roadmap.append(f"{step_num}. Build a hands-on project incorporating {missing_skills[0] if missing_skills else 'required stack'}")
    step_num += 1
    roadmap.append(f"{step_num}. Update resume to showcase hands-on project and GitHub repository")

    return {
        "matchScore": match_score,
        "matchedSkills": matched_skills,
        "missingSkills": missing_skills,
        "strengths": parsed_profile.get("strengths", ["Strong candidate foundation"]),
        "improvements": improvements,
        "recommendation": recommendation,
        "roadmap": roadmap
    }
