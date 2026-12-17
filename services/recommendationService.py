from typing import Any, Dict, List


def detect_career_level(percentage: int) -> str:
    if percentage < 40:
        return "Beginner"
    if percentage < 60:
        return "Intermediate"
    if percentage < 80:
        return "Advanced"
    return "Expert"


def career_recommendations(percentage: int) -> List[str]:
    if percentage < 40:
        return ["Trainee", "Intern", "Beginner Programs"]
    if percentage < 60:
        return ["Junior Roles", "Entry Level Positions"]
    if percentage < 80:
        return ["Mid Level Roles", "Associate Roles"]
    return ["Senior Roles", "Specialist Roles", "Leadership Track"]


def generate_learning_roadmap(skill_gaps: List[str]) -> List[Dict[str, Any]]:
    # Keep it generic and structured; UI will render weeks.
    phases = [
        ("Week 1", "Foundation Phase", "Beginner"),
        ("Week 2", "Foundation Phase", "Beginner"),
        ("Week 3", "Intermediate Phase", "Intermediate"),
        ("Week 4", "Intermediate Phase", "Intermediate"),
        ("Week 5", "Advanced Phase", "Advanced"),
        ("Week 6", "Advanced Phase", "Advanced"),
    ]

    roadmap = []
    for i, skill in enumerate(skill_gaps[:6]):
        week, phase, difficulty = phases[i]
        roadmap.append({
            "week": i + 1,
            "skill": str(skill).title(),
            "phase": phase,
            "difficulty": difficulty,
            "tasks": [
                f"Learn core concepts of {skill}",
                f"Practice {skill} tutorials",
                f"Build a mini project using {skill}",
            ],
        })

    return roadmap


def job_matching_engine(domain: str, percentage: int, skill_gaps: List[str]) -> List[Dict[str, Any]]:
    # Simple rules-based placeholder matching engine.
    # Structure is future-ready.
    role_templates = {
        "Computer Programming": ["Software Engineer", "Backend Developer", "Platform Engineer"],
        "Data Science": ["Data Analyst", "Data Scientist", "ML Engineer"],
        "Software Proficiency": ["Software Engineer", "QA Automation Engineer", "Technical Specialist"],
        "Design Engineering": ["Design Engineer", "Systems Engineer", "Product Engineer"],
        "Digital Marketing": ["Growth Marketer", "Digital Marketing Specialist", "SEO Analyst"],
        "Technical Writing": ["Technical Writer", "Documentation Specialist", "Content Engineer"],
        "AI & Generative AI": ["AI Engineer", "Generative AI Specialist", "ML Engineer"],
        "Cloud & DevOps": ["DevOps Engineer", "Cloud Engineer", "SRE"],
        "Cybersecurity": ["Security Analyst", "Security Engineer", "SOC Analyst"],
    }

    roles = role_templates.get(domain, ["Entry Level Specialist"])[:3]
    results = []
    for r in roles:
        match = max(0, min(100, int(round(percentage * 0.9 + (100 - len(skill_gaps) * 5) * 0.1))))
        required_skills = [s for s in skill_gaps[:3]]
        missing_skills = [s for s in skill_gaps[:3]]
        results.append({
            "match": match,
            "jobTitle": r,
            "requiredSkills": required_skills,
            "missingSkills": missing_skills,
        })

    return results

