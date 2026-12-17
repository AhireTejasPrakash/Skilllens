import os
import random
import re
import numpy as np
import pandas as pd
from flask import Flask, request, jsonify, render_template, send_file
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import PyPDF2
from urllib.parse import quote_plus

import yake

import difflib
import re
from nltk.stem import PorterStemmer
# Download nltk data if needed: nltk.download('punkt', quiet=True)
stemmer = PorterStemmer()

def normalize_skill(skill):
    skill = re.sub(r'[^a-zA-Z0-9\s]', '', skill.lower().strip())
    return ' '.join(stemmer.stem(word) for word in skill.split() if len(word) > 2)

def extract_skills(text):
    # YAKE fallback + normalization + common tech skills boost
    kw_extractor = yake.KeywordExtractor(lan="en", n=1, top=20)
    keywords = kw_extractor.extract_keywords(text)
    skills = []
    for kw in keywords:
        word = normalize_skill(kw[0])
        if len(word) > 2 and word not in ["experienc", "knowledg", "skill", "abil"]:
            skills.append(word)
    
    # Add common tech patterns
    tech_patterns = re.findall(r'\b(react|python|java|sql|docker|aws|azure|javascript|node\.?js?|angular|vue|tensorflow|pandas|numpy|git|docker|kubernetes|linux|aws|azure|gcp)\b', text, re.I)
    skills.extend([s.lower() for s in tech_patterns])
    
    return list(set(skills))





ROADMAP_LINKS = {

    "python": "https://roadmap.sh/backend",

    "machine learning": "https://roadmap.sh/ai-data-scientist",

    "deep learning": "https://roadmap.sh/ai-data-scientist",

    "data analysis": "https://roadmap.sh/data-analyst",

    "sql": "https://roadmap.sh/data-analyst",

    "cloud computing": "https://roadmap.sh/devops",

    "docker": "https://roadmap.sh/devops",

    "devops": "https://roadmap.sh/devops",

    "react": "https://roadmap.sh/frontend",

    "javascript": "https://roadmap.sh/frontend",

    "cybersecurity": "https://roadmap.sh/cyber-security"
}

SKILL_RESOURCES = {
     
    "python": {
        "youtube": "https://www.youtube.com/playlist?list=PL-osiE80TeTt2d9bfVyTiXJA-UTHn6WwU",
        "coursera": "https://www.coursera.org/specializations/python"
    },

    "machine learning": {
        "youtube": "https://www.youtube.com/playlist?list=PLZsOBAyNTZwY0aG5n9zV5IhXH2F6E3zE1",
        "coursera": "https://www.coursera.org/learn/machine-learning"
    },

    "deep learning": {
        "youtube": "https://www.youtube.com/playlist?list=PLkDaE6sCZn6FNC6YRfRQc_FbeQrF8BwGI",
        "coursera": "https://www.coursera.org/specializations/deep-learning"
    },

    "docker": {
        "youtube": "https://www.youtube.com/playlist?list=PLDoPjvoNmBAySxQHq1xqYq0P3n5q7G",
        "coursera": "https://www.coursera.org/learn/docker"
    },

    "aws": {
        "youtube": "https://www.youtube.com/playlist?list=PL9n0l8rSshSm5tX9Y8q0kM0p5M9Q0tqgH",
        "coursera": "https://www.coursera.org/specializations/aws-cloud"
    },

    "react": {
        "youtube": "https://www.youtube.com/playlist?list=PLu0W_9lII9agx66oZnT6IyhcMIbUMNMdt",
        "coursera": "https://www.coursera.org/learn/react-basics"
    },

    "sql": {
        "youtube": "https://www.youtube.com/playlist?list=PL08903FB7ACA1C2FB",
        "coursera": "https://www.coursera.org/learn/sql-for-data-science"
    }

}


CAREER_PATHS = {

    "data analyst": [
        "Junior Data Analyst",
        "Data Analyst",
        "Senior Data Analyst",
        "Data Scientist",
        "AI Engineer"
    ],

    "machine learning engineer": [
        "ML Intern",
        "Machine Learning Engineer",
        "Senior ML Engineer",
        "AI Architect",
        "Head of AI"
    ],

    "software engineer": [
        "Junior Developer",
        "Software Engineer",
        "Senior Engineer",
        "Tech Lead",
        "Engineering Manager"
    ]
}

PROJECT_IDEAS = {
    "python": "Build a data analysis script for stock prices",
    "machine learning": "Build a customer churn prediction model",
    "data analysis": "Analyze Netflix dataset and create dashboard",
    "sql": "Design a database for an e-commerce platform",
    "docker": "Containerize a Flask API and deploy it",
}


# ================= INIT =================

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ================= LOAD DATASET =================

print("Loading dataset...")
jobs_df = pd.read_csv("data/jobs.csv")

jobs_df["skills"] = jobs_df["job_skills"].fillna("").apply(
    lambda x: [s.strip().lower() for s in str(x).split(",") if s.strip()]
)

def clean_job_title(link):

    slug = link.split("/")[-1]

    # remove numbers
    slug = re.sub(r"\d+", "", slug)

    # remove company part
    if "-at-" in slug:
        slug = slug.split("-at-")[0]

    # remove extra words like remote, contract etc
    slug = re.sub(r"\b(remote|contract|internship|fulltime|parttime)\b", "", slug)

    # replace hyphens with spaces
    slug = slug.replace("-", " ").strip()

    # keep only first 3 words (important)
    words = slug.split()[:3]

    return " ".join(words).title()

jobs_df["title"] = jobs_df["job_link"].apply(clean_job_title)

industry_roles = jobs_df.to_dict(orient="records")

# ================= LOAD EMBEDDINGS =================

print("Loading saved embeddings...")
job_embeddings = np.load("data/job_embeddings.npy")
print("Embeddings shape:", job_embeddings.shape)

model = SentenceTransformer("all-MiniLM-L6-v2")

LAST_ANALYSIS = {}

# ================= ROUTES =================

@app.route("/")
def landing():
    return render_template("landing.html")

@app.route("/market")
def market():
    return render_template("market.html")

@app.route("/results")
def results():
    return render_template("results.html")

@app.route("/job-analyzer")
def job_analyzer():
    return render_template("job_analyzer.html")

@app.route("/job-results")
def job_results():
    return render_template("job_results.html")

# ================= SALARY ENGINE =================
def estimate_salary(score, role_index):
    """
    Dynamic salary calculation based on:
    - Match score
    - Rank position
    - Small deterministic variation
    """

    base = 300000

    # Score impact
    score_component = score * 8000   # stronger impact

    # Higher ranked roles get slightly higher salary
    rank_bonus = (10 - role_index) * 15000

    salary = int(base + score_component + rank_bonus)

    return salary

# ================= Assement result =================

@app.route("/assessment")
def assessment():
    return render_template("assessment.html")


@app.route("/assessment-result")
def assessment_result():
    return render_template("assessment_result.html")


@app.route("/api/assessment-questions", methods=["GET"])
def api_assessment_questions():
    # Loads questions from data/data/questions.json (20Q mixed by difficulty)
    try:
        import json
        with open("data/data/questions.json", "r", encoding="utf-8") as f:
            questions = json.load(f)
        # Ensure array
        if isinstance(questions, dict) and "questions" in questions:
            questions = questions["questions"]
        return jsonify(questions)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/assessment-submit", methods=["POST"])
def api_assessment_submit():
    """Scores assessment and returns payload for assessment_result.html."""
    try:
        data = request.get_json() or {}
        answers = data.get("answers", [])
        behavior = data.get("behavior", {})
        if not answers:
            return jsonify({"error": "No answers provided"}), 400

        # Points mapping per difficulty
        points_map = {
            "easy": 1,
            "intermediate": 2,
            "intermediate_advanced": 3,
            "intermediate+": 3,
            "intermediate advanced": 3,
            "advanced": 4,
            "advanced+": 4,
        }

        easy = intermediate = intermediateAdvanced = advanced = 0
        easyMax = intermediateMax = intermediateAdvancedMax = advancedMax = 0

        scoreTotal = 0
        scoreMax = len(answers) * 4  # upper bound, we normalize after per difficulty

        strengths = []
        missingSkills = []

        # Collect skill frequencies
        skill_correct = {}
        skill_incorrect = {}

        for a in answers:
            diff = str(a.get("difficulty", "easy"))
            correct_idx = a.get("correctOptionIndex")
            sel_idx = a.get("selectedOptionIndex")
            is_correct = (sel_idx is not None) and (sel_idx == correct_idx)

            pts = points_map.get(diff, 1)
            scoreTotal += pts if is_correct else 0

            # difficulty breakdown counts
            if diff == "easy":
                easyMax += 1
                if is_correct: easy += 1
            elif diff == "intermediate":
                intermediateMax += 1
                if is_correct: intermediate += 1
            elif diff in ["intermediate_advanced", "intermediate+", "intermediate advanced"]:
                intermediateAdvancedMax += 1
                if is_correct: intermediateAdvanced += 1
            else:
                advancedMax += 1
                if is_correct: advanced += 1

            # skill tagging
            for s in (a.get("targetSkills") or []):
                key = str(s).strip()
                if not key:
                    continue
                if is_correct:
                    skill_correct[key] = skill_correct.get(key, 0) + 1
                else:
                    skill_incorrect[key] = skill_incorrect.get(key, 0) + 1

        # Strengths: top correct skills, Missing: top incorrect skills
        strengths = [k for k, _ in sorted(skill_correct.items(), key=lambda x: x[1], reverse=True)][:6]
        missingSkills = [k for k, _ in sorted(skill_incorrect.items(), key=lambda x: x[1], reverse=True)][:6]

        # Determine career paths / roles based on missing skills
        missing_lower = " ".join(missingSkills).lower()
        roles = []
        if any(x in missing_lower for x in ["python", "programming", "variables", "algorithms"]):
            roles.append({"name": "Software Engineer", "match": min(100, 40 + intermediate * 10)})
        if any(x in missing_lower for x in ["sql", "data"]):
            roles.append({"name": "Data Analyst", "match": min(100, 40 + intermediate * 10)})
        if any(x in missing_lower for x in ["cloud", "devops", "docker", "aws"]):
            roles.append({"name": "DevOps Engineer", "match": min(100, 40 + advanced * 10)})
        if not roles:
            roles = [
                {"name": "Entry Level Specialist", "match": 45},
                {"name": "Junior Developer", "match": 52},
                {"name": "Associate Analyst", "match": 48},
            ]

        # Learning roadmap: use existing generate_roadmap from market section
        roadmap = generate_roadmap(missingSkills)

        # Overall percentage normalized by max possible per question
        # Compute max points based on difficulty present
        maxPoints = 0
        for a in answers:
            diff = str(a.get("difficulty", "easy"))
            maxPoints += points_map.get(diff, 1)
        overall = 0 if maxPoints == 0 else int(round((scoreTotal / maxPoints) * 100))

        # Human / AI heuristic
        avgResponseMs = behavior.get("avgResponseTimeMs", 0) or 0
        pasteAttempts = behavior.get("pasteAttempts", data.get("behavior", {}).get("pasteAttempts", 0))
        tabSwitches = behavior.get("tabSwitches", 0)
        fullscreenViolations = behavior.get("fullscreenViolations", 0)

        suspicious = 0
        if avgResponseMs > 0 and avgResponseMs < 4500:  # too fast
            suspicious += 25
        if pasteAttempts >= 3:
            suspicious += 25
        if tabSwitches >= 2:
            suspicious += 20
        if fullscreenViolations >= 1:
            suspicious += 30

        aiProbabilityScore = min(95, suspicious)
        humanScore = max(5, 100 - aiProbabilityScore)
        aiProbability = "Low" if aiProbabilityScore < 30 else ("Medium" if aiProbabilityScore < 60 else "High")

        payload = {
            "overallScore": overall,
            "humanScore": humanScore,
            "easy": easy,
            "intermediate": intermediate,
            "intermediateAdvanced": intermediateAdvanced,
            "advanced": advanced,
            "strengths": strengths,
            "missingSkills": missingSkills,
            "roles": roles,
            "roadmap": roadmap,
            "pasteAttempts": int(pasteAttempts or 0),
            "tabSwitches": int(tabSwitches or 0),
            "avgResponseTime": round((avgResponseMs or 0) / 1000, 1),
            "aiProbability": aiProbability,
            "radarLabels": [
                "Programming",
                "Algorithms",
                "Architecture",
                "Concurrency",
                "Distributed Systems"
            ],
            "radarValues": [
                min(100, 30 + intermediate * 10),
                min(100, 30 + easy * 10),
                min(100, 30 + advanced * 10),
                min(100, 20 + intermediateAdvanced * 12),
                min(100, 25 + advanced * 8)
            ]
        }

        return jsonify(payload)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ================= CAREER PREDICTION =================

def predict_career(resume_skills):

    career_map = {

        "python": [
            "Data Scientist",
            "Machine Learning Engineer",
            "AI Engineer"
        ],

        "sql": [
            "Data Analyst",
            "Business Analyst",
            "Data Engineer"
        ],

        "machine learning": [
            "Machine Learning Engineer",
            "AI Engineer",
            "Data Scientist"
        ],

        "cloud computing": [
            "Cloud Engineer",
            "DevOps Engineer",
            "Solutions Architect"
        ],

        "cybersecurity": [
            "Security Analyst",
            "Ethical Hacker",
            "Security Engineer"
        ]
    }

    predictions = []

    for skill in resume_skills:

        if skill in career_map:
            predictions.extend(career_map[skill])

    # remove duplicates
    predictions = list(set(predictions))

    return predictions[:3]

# ================= ROADMAP =================

def generate_roadmap(missing_skills):

    roadmap = []

    phases = [
        ("Foundation Phase", "Beginner"),
        ("Foundation Phase", "Beginner"),
        ("Intermediate Phase", "Intermediate"),
        ("Intermediate Phase", "Intermediate"),
        ("Advanced Phase", "Advanced"),
        ("Advanced Phase", "Advanced")
    ]

    for i, skill in enumerate(missing_skills[:6]):

        phase, difficulty = phases[i]

        skill_clean = skill.lower().strip()

        youtube = f"https://www.youtube.com/results?search_query={skill_clean}+full+course+playlist"
        coursera = f"https://www.coursera.org/search?query={skill_clean}"
        github = f"https://github.com/search?q={skill_clean}+project"
        kaggle = f"https://www.kaggle.com/search?q={skill_clean}"

        project = PROJECT_IDEAS.get(skill_clean, f"Build a real world project using {skill}")

        roadmap_link = ROADMAP_LINKS.get(skill_clean, "https://roadmap.sh")

        roadmap.append({

            "week": i + 1,
            "skill": skill.title(),
            "phase": phase,
            "difficulty": difficulty,

            "tasks": [
                f"Learn core concepts of {skill}",
                f"Practice {skill} tutorials",
                f"Build a mini project using {skill}",
                "Upload your work to GitHub",
                "Practice interview questions"
            ],

            "project": project,

            "resources": {
                "youtube": youtube,
                "course": coursera,
                "github": github,
                "practice": kaggle,
                "roadmap": roadmap_link
            }
        })

    return roadmap

# ================= PDF TEXT EXTRACTOR =================

def extract_pdf_text(file):

    reader = PyPDF2.PdfReader(file, strict=False)
    text = ""

    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text()

    return text.lower()

# ================= MARKET ANALYSIS =================

@app.route("/analyze-market", methods=["POST"])
def analyze_market():

    data = request.get_json()

    # Get skills safely
    user_skills = [str(s).lower() for s in data.get("skills", [])]

    if not user_skills:
        return jsonify({"results": []})

    # ===== Semantic Embedding =====
    user_embedding = model.encode(
        " ".join(user_skills),
        convert_to_numpy=True
    ).reshape(1, -1)

    similarities = cosine_similarity(user_embedding, job_embeddings)[0]
    top_k = min(10, len(similarities))
    top_indices = np.argsort(similarities)[-top_k:][::-1]

    results = []

    for rank, idx in enumerate(top_indices):
        job = industry_roles[idx]

        raw_score = float(similarities[idx])
        job_skills = job["skills"]

        matched = [skill for skill in user_skills if skill in job_skills]
        missing = list(set(job_skills) - set(user_skills))

        overlap_ratio = len(matched) / max(1, len(job_skills))

        final_score = float(round(
            (raw_score * 0.6 + overlap_ratio * 0.4) * 100,
            2
        ))

        salary = int(estimate_salary(final_score, rank))

        role_title = job["title"]

        linkedin_query = quote_plus(role_title)
        indeed_query = quote_plus(role_title)
        naukri_query = role_title.replace(" ", "-").lower()

        linkedin_link = f"https://www.linkedin.com/jobs/search/?keywords={linkedin_query}&location=India&f_TPR=r604800"
        indeed_link = f"https://in.indeed.com/jobs?q={indeed_query}&l=India&fromage=1"
        naukri_link = f"https://www.naukri.com/{naukri_query}-jobs"

        job_count = random.randint(1500, 8000)
        growth = random.randint(8, 30)

        demand_score = min(100, int((job_count / 8000) * 70 + growth))

        career_path = CAREER_PATHS.get(role_title.lower(), [])

        results.append({
            "role": job["title"],
            "careerPath": career_path,
            "linkedin": linkedin_link,
            "indeed": indeed_link,
            "naukri": naukri_link,
            "matchScore": final_score,
            "salary": salary,
            "jobCount": job_count,
            "growth": growth,
            "demandScore": demand_score,
            "matchedSkills": matched,
            "missingSkills": missing,
            "technicalScore": round(raw_score * 100, 2),
            "skillFitScore": round(overlap_ratio * 100, 2),
            "marketReadiness": min(100, final_score + 8),
            "roadmap": generate_roadmap(missing)
        })

    # SAVE ANALYSIS
    LAST_ANALYSIS["market"] = results

    return jsonify({"results": results})
# ================= RESUME VS JOB ANALYZER =================

@app.route("/analyze-job", methods=["POST"])
def analyze_job():

    resume_file = request.files.get("resume")
    job_file = request.files.get("job")

    if not resume_file or not job_file:
        return jsonify({"error": "Both files required"}), 400

    import re

    resume_text = extract_pdf_text(resume_file)
    job_text = extract_pdf_text(job_file)

    resume_text = re.sub(r'[^a-zA-Z ]', ' ', resume_text.lower())
    job_text = re.sub(r'[^a-zA-Z ]', ' ', job_text.lower())
    
    # ================= CLEAN SKILL LIST =================
    all_skills = list(
        set(
            skill
            for skills in jobs_df["skills"]
            for skill in skills
        )
    )

    # remove short/invalid tokens
    all_skills = [
        s.strip().lower()
        for s in all_skills
        if isinstance(s, str) and len(s.strip()) > 3
    ]

    # ================= SKILL EXTRACTION =================
    resume_skills = extract_skills(resume_text)
    job_required = extract_skills(job_text)

    # 🔥 MAP TO REAL SKILLS
    resume_skills = [s for s in all_skills if s in resume_text]
    job_required = [s for s in all_skills if s in job_text]

    # ===== Career Prediction ===== (always run)
    career_predictions = predict_career(resume_skills)

    # fallback if empty  
    if not job_required:
        job_required = [s for s in all_skills if s in job_text]

    # ================= MATCHING + MISSING =================
    matching = sorted(set(resume_skills).intersection(job_required))
    missing = sorted(set(job_required) - set(resume_skills))

    # clean results
    matching = sorted(matching)[:15]
    missing = sorted(missing)[:15]
    job_required = sorted(job_required)[:20]

    # ================= MATCH SCORE =================
    match_score = round(
        (len(matching) / max(1, len(job_required))) * 100,
        2
    )

    # ================= ATS ANALYSIS =================
    # Keyword score
    keyword_score = round(
        (len(matching) / max(1, len(job_required))) * 100,
        2
    )

    # Resume length score
    word_count = len(resume_text.split())

    if 400 <= word_count <= 900:
        length_score = 100
    elif word_count < 400:
        length_score = 60
    else:
        length_score = 70

    # Skill coverage
    skill_coverage = round(
        (len(resume_skills) / max(1, len(all_skills))) * 100,
        2
    )

    # Final ATS score
    ats_score = round(
        (keyword_score * 0.6 + length_score * 0.2 + skill_coverage * 0.2),
        2
    )

    result = {
        "matchScore": match_score,
        "matchingSkills": matching,
        "missingSkills": missing,
        "requiredSkills": job_required,
        "careerPredictions": career_predictions,
        "ats": {
            "atsScore": ats_score,
            "keywordScore": keyword_score,
            "lengthScore": length_score,
            "skillCoverage": skill_coverage,
            "wordCount": word_count
        }
    }

    LAST_ANALYSIS["job"] = result

    return jsonify(result)
    
# ================= RULE-BASED CHAT =================

@app.route("/chat", methods=["POST"])
def chat():

    user_message = request.get_json().get("message", "").lower()
    market_data = LAST_ANALYSIS.get("market", [])

    if not market_data:
        return jsonify({"reply": "Please run a market analysis first."})

    best = market_data[0]

    if "salary" in user_message:
        return jsonify({
            "reply": f"Your estimated salary for {best['role']} is approximately ₹{best['salary']:,} per year."
        })

    elif "improve" in user_message or "missing" in user_message:
        missing = ", ".join(best["missingSkills"][:5])
        return jsonify({
            "reply": f"To increase your match score, focus on learning: {missing}."
        })
    
    elif "skill" in user_message:

        next_skill = best["missingSkills"][0] if best["missingSkills"] else "advanced topics"

        return jsonify({
            "reply": f"The most important skill for {best['role']} is {next_skill}. Learning it can significantly improve your match score."
        })
    
    elif "salary increase" in user_message:

        skill = best["missingSkills"][0] if best["missingSkills"] else "advanced skills"

        return jsonify({
            "reply": f"Learning {skill} could increase your salary potential by improving your market readiness."
        })

    elif "roadmap" in user_message:
        roadmap_summary = "\n".join([
            f"Week {r['week']}: {r['skill']}"
            for r in best["roadmap"]
        ])
        return jsonify({
            "reply": f"Here is your structured roadmap:\n{roadmap_summary}"
        })

    elif "match" in user_message:
        return jsonify({
            "reply": f"You currently have a {best['matchScore']}% alignment with {best['role']}."
        })

    elif "trend" in user_message:
        top_skills = jobs_df["skills"].explode().value_counts().head(5).index.tolist()
        return jsonify({
            "reply": f"Top trending skills in India: {', '.join(top_skills)}."
        })

    else:
        return jsonify({
            "reply": f"You are best aligned with {best['role']} at {best['matchScore']}% match. Ask about salary, roadmap, missing skills, or trends."
        })

# ================= REPORT =================
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import time

from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import time

@app.route("/generate-report", methods=["POST"])
def generate_report():
    try:
        print("🔥 /generate-report called")

        # ===== GET DATA =====
        data = request.get_json()
        print("📦 Incoming data:", data)

        if not data or "results" not in data:
            return jsonify({"error": "Invalid request. No results provided"}), 400

        results = data.get("results", [])

        if not results:
            return jsonify({"error": "Results list is empty"}), 400

        # ===== CREATE PDF IN MEMORY =====
        from io import BytesIO
        buffer = BytesIO()

        doc = SimpleDocTemplate(buffer)
        styles = getSampleStyleSheet()
        elements = []

        import time
        filename = f"skilllens_report_{int(time.time())}.pdf"

        # ===== TITLE =====
        elements.append(Paragraph("<b>SkillLens AI Career Report</b>", styles["Title"]))
        elements.append(Spacer(1, 10))

        elements.append(Paragraph(
            "Personalized Career Insights & Market Analysis",
            styles["Normal"]
        ))
        elements.append(Spacer(1, 20))

        # ===== LOOP THROUGH ROLES =====
        for role in results:
            role_name = role.get("role", "N/A")
            match_score = role.get("matchScore", 0)
            salary = role.get("salary", 0)
            job_count = role.get("jobCount", 0)
            growth = role.get("growth", 0)

            matched = ", ".join(role.get("matchedSkills", [])[:5]) or "N/A"
            missing = ", ".join(role.get("missingSkills", [])[:5]) or "N/A"

            # Role Title
            elements.append(Paragraph(f"<b>{role_name}</b>", styles["Heading2"]))
            elements.append(Spacer(1, 8))

            # Metrics
            elements.append(Paragraph(f"<b>Match Score:</b> {match_score}%", styles["Normal"]))
            elements.append(Paragraph(f"<b>Salary:</b> ₹{salary:,}", styles["Normal"]))
            elements.append(Paragraph(f"<b>Jobs Available:</b> {job_count}", styles["Normal"]))
            elements.append(Paragraph(f"<b>Growth:</b> +{growth}%", styles["Normal"]))

            elements.append(Spacer(1, 10))

            # Skills
            elements.append(Paragraph(f"<b>Matched Skills:</b> {matched}", styles["Normal"]))
            elements.append(Paragraph(f"<b>Missing Skills:</b> {missing}", styles["Normal"]))

            elements.append(Spacer(1, 15))

            # Divider
            elements.append(Paragraph("------------------------------------------------------", styles["Normal"]))
            elements.append(Spacer(1, 15))

        # ===== BUILD PDF =====
        doc.build(elements)
        buffer.seek(0)

        print("✅ PDF GENERATED SUCCESSFULLY")

        # ===== RETURN FILE =====
        return send_file(
            buffer,
            as_attachment=True,
            download_name=filename,
            mimetype="application/pdf"
        )

    except Exception as e:
        print("❌ ERROR IN REPORT:", str(e))
        return jsonify({"error": str(e)}), 500

# ================= RUN =================

# ================= SKILL ANALYSIS (NEW FLOW) =================

from services.assessmentService import DOMAINS as SKILL_DOMAINS, build_exam
from services.assessmentService import load_domain_questions
from services.scoringService import score_exam
from services.recommendationService import detect_career_level, career_recommendations, generate_learning_roadmap, job_matching_engine
from services.behaviorAnalysisService import human_verification as compute_human_verification


@app.route("/skill-analysis")
def skill_analysis_domain_selection():
    return render_template("skill-analysis_domain_selection.html")


@app.route("/skill-analysis/exam")
def skill_analysis_exam_shell():
    return render_template("skill-analysis_exam.html")


@app.route("/skill-analysis/report")
def skill_analysis_report_shell():
    return render_template("skill-analysis_report.html")


@app.route("/api/skill-analysis/domains", methods=["GET"])
def api_skill_analysis_domains():
    return jsonify({"domains": SKILL_DOMAINS})


@app.route("/api/skill-analysis/generate-exam", methods=["POST"])
def api_skill_analysis_generate_exam():
    data = request.get_json() or {}
    domain = data.get("domain")
    if not domain:
        return jsonify({"error": "Missing domain"}), 400
    if domain not in SKILL_DOMAINS:
        return jsonify({"error": "Invalid domain"}), 400

    try:
        exam = build_exam(domain)
        return jsonify(exam)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/skill-analysis/submit", methods=["POST"])
def api_skill_analysis_submit():
    data = request.get_json() or {}
    domain = data.get("domain")
    answers = data.get("answers") or []
    behavior = data.get("behavior") or {}

    if not domain or domain not in SKILL_DOMAINS:
        return jsonify({"error": "Invalid domain"}), 400
    if not answers:
        return jsonify({"error": "No answers provided"}), 400

    scoring = score_exam({"domain": domain}, answers)

    # Human verification heuristic
    human = compute_human_verification(behavior)

    # Learning roadmap
    skill_gaps = scoring.get("skillGaps", [])
    roadmap = generate_learning_roadmap(skill_gaps)

    percentage = scoring.get("percentage", 0)
    career_level = detect_career_level(percentage)
    career_recs = career_recommendations(percentage)

    # Job matching engine placeholder
    job_matches = job_matching_engine(domain, percentage, skill_gaps)

    readiness = max(0, min(100, int(round(percentage * 0.9 + (human.get("humanScore", 50) * 0.1)))))

    payload = {
        "examId": data.get("examId"),
        "domain": domain,
        "totalScore": scoring.get("totalScore"),
        "percentage": scoring.get("percentage"),
        "difficultyBreakdown": scoring.get("difficultyBreakdown"),
        "easy": scoring.get("easy"),
        "intermediate": scoring.get("intermediate"),
        "intermediateAdvanced": scoring.get("intermediateAdvanced"),
        "advanced": scoring.get("advanced"),
        "strengths": scoring.get("strengths"),
        "skillGaps": scoring.get("skillGaps"),
        "roadmap": roadmap,
        "careerLevelDetection": career_level,
        "careerRecommendations": career_recs,
        "jobMatchingEngine": job_matches,
        "readinessScore": readiness,
        "humanVerification": human,

        # Stored anti-cheat violations (required)
        "focusViolations": int(behavior.get("focusViolations", 0) or 0),
        "fullscreenViolations": int(behavior.get("fullscreenViolations", 0) or 0),

        # Pass-through counters for report UI
        "pasteAttempts": int(behavior.get("pasteAttempts", 0) or 0),
        "tabSwitches": int(behavior.get("tabSwitches", 0) or 0),
        "avgResponseTime": round((behavior.get("avgResponseTimeMs", 0) or 0) / 1000, 1),
        "aiProbability": human.get("aiProbability"),
    }

    return jsonify(payload)


if __name__ == "__main__":
    app.run(debug=True,use_reloader=False)
