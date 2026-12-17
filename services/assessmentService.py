import json
import os
import random
from typing import Dict, List, Any, Tuple


DOMAINS = [
    "Computer Programming",
    "Data Science",
    "Software Proficiency",
    "Design Engineering",
    "Digital Marketing",
    "Technical Writing",
    "AI & Generative AI",
    "Cloud & DevOps",
    "Cybersecurity",
]


def _domain_slug(domain: str) -> str:
    # Match existing filenames in data/assessments/<slug>.json
    return (
        domain.lower()
        .replace("&", "and")
        .replace(" ", "_")
        .replace("_and_", "_and_")
        .replace("__", "_")
    )


def _default_domain_filename(domain: str) -> str:
    # Explicit mapping to ensure compatibility with existing folder names.
    mapping = {
        "Computer Programming": "computer_programming.json",
        "Data Science": "data_science.json",
        "Software Proficiency": "software_proficiency.json",
        "Design Engineering": "design_engineering.json",
        "Digital Marketing": "digital_marketing.json",
        "Technical Writing": "technical_writing.json",
        "AI & Generative AI": "ai_generative_ai.json",
        "Cloud & DevOps": "cloud_devops.json",
        "Cybersecurity": "cybersecurity.json",
    }
    return mapping[domain]


def load_domain_questions(domain: str) -> List[Dict[str, Any]]:
    """Load 100 MCQs for the selected domain.

    Priority:
    - data/questions/<domain>.json (per spec)
    - data/assessments/<existing-domain>.json (current repo)
    """
    filename = _default_domain_filename(domain)

    candidates = [
        os.path.join("data", "questions", filename),
        os.path.join("data", "assessments", filename),
        # If per-domain assessment files are missing/empty, fall back to the single questions bucket.
        os.path.join("data", "data", "questions.json"),
    ]

    last_err = None
    for path in candidates:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    raw = f.read().strip()
                    if not raw:
                        raise ValueError(f"Empty questions file: {path}")
                    payload = json.loads(raw)

                # Accept either list or {questions:[...]} or legacy shapes
                if isinstance(payload, dict):
                    if "questions" in payload:
                        payload = payload["questions"]
                    elif "data" in payload:
                        payload = payload["data"]
                    elif "totalQuestions" in payload and "questions" in payload:
                        payload = payload["questions"]


                if not isinstance(payload, list):
                    raise ValueError(f"Invalid questions format in {path}")
                return payload
            except Exception as e:
                last_err = e
                continue


    raise FileNotFoundError(
        f"No valid question file found for domain '{domain}'. Tried: {candidates}. Last error: {last_err}"
    )




def _normalize_question(q: Dict[str, Any], idx: int) -> Dict[str, Any]:
    # Standardize shape expected by frontend.
    # Expected: id, difficulty, question, options, answerIndex, targetSkills
    difficulty = q.get("difficulty") or q.get("level") or "easy"
    question = q.get("question") or q.get("prompt") or ""
    options = q.get("options") or q.get("answers")
    if isinstance(options, dict):
        # uncommon; keep stable order
        options = list(options.values())

    answer_index = q.get("answerIndex")
    if answer_index is None:
        answer_index = q.get("correctOptionIndex")

    target_skills = q.get("targetSkills") or q.get("skills") or []
    if target_skills is None:
        target_skills = []

    return {
        "id": q.get("id", idx + 1),
        "difficulty": str(difficulty),
        "question": str(question),
        "options": list(options) if options is not None else [],
        "answerIndex": int(answer_index) if answer_index is not None else 0,
        "targetSkills": list(target_skills),
    }


def select_20_questions(domain_questions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Create 20 random questions based on difficulty buckets.

    Spec distribution by ID ranges:
    - Easy: IDs 1-25 (random 5)
    - Intermediate: IDs 26-50 (random 5)
    - Intermediate Advanced: IDs 51-75 (random 5)
    - Advanced: IDs 76-100 (random 5)

    We assume the incoming JSON has stable 1..100 IDs.
    """
    if len(domain_questions) < 100:
        # fallback to available size by cycling
        domain_questions = (domain_questions * ((100 // len(domain_questions)) + 1))[:100]

    by_id: Dict[int, Dict[str, Any]] = {}
    for i, q in enumerate(domain_questions[:100]):
        qid = int(q.get("id", i + 1))
        by_id[qid] = q

    def pick_range(a: int, b: int, k: int) -> List[Dict[str, Any]]:
        ids = [i for i in range(a, b + 1) if i in by_id]
        if len(ids) < k:
            ids = (ids * ((k // max(1, len(ids))) + 1))[:k]
        k_eff = min(k, len(ids))
        chosen_ids = random.sample(ids, k_eff)
        # If not enough questions in range, allow repeats from whatever is available in-range.
        while len(chosen_ids) < k:
            chosen_ids.append(random.choice(chosen_ids) if chosen_ids else random.choice(list(by_id.keys())))
        return [_normalize_question(by_id[cid], cid - 1) for cid in chosen_ids]

    easy = pick_range(1, 25, 5)
    intermediate = pick_range(26, 50, 5)
    intermediate_adv = pick_range(51, 75, 5)
    advanced = pick_range(76, 100, 5)

    # Tag difficulties to match scoring mapping
    for q in easy:
        q["difficulty"] = "easy"
    for q in intermediate:
        q["difficulty"] = "intermediate"
    for q in intermediate_adv:
        q["difficulty"] = "intermediate_advanced"
    for q in advanced:
        q["difficulty"] = "advanced"

    exam = easy + intermediate + intermediate_adv + advanced
    random.shuffle(exam)
    # Ensure answerIndex + options exist
    exam = [
        {
            "id": q["id"],
            "question": q["question"],
            "options": q["options"],
            "difficulty": q["difficulty"],
            "answerIndex": q["answerIndex"],
            "targetSkills": q.get("targetSkills", []),
        }
        for q in exam
    ]

    return exam


def build_exam(domain: str) -> Dict[str, Any]:
    domain_questions = load_domain_questions(domain)
    selected = select_20_questions(domain_questions)
    exam_id = f"exam_{domain.lower().replace(' ','_').replace('&','and')}_{random.randint(1000,9999)}"
    return {"examId": exam_id, "domain": domain, "questions": selected}

