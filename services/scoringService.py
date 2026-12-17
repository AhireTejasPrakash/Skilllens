from typing import Any, Dict, List, Tuple


POINTS_MAP = {
    "easy": 1,
    "intermediate": 2,
    "intermediate_advanced": 3,
    "intermediate+": 3,
    "intermediate advanced": 3,
    "advanced": 4,
    "advanced+": 4,
}


def score_exam(exam: Dict[str, Any], answers_payload: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Score and compute breakdown.

    answers_payload items should include:
      - difficulty
      - correctOptionIndex
      - selectedOptionIndex
      - targetSkills
    """

    easy = intermediate = intermediateAdvanced = advanced = 0
    easyMax = intermediateMax = intermediateAdvancedMax = advancedMax = 0

    scoreTotal = 0
    scoreMax = 0

    skill_correct: Dict[str, int] = {}
    skill_incorrect: Dict[str, int] = {}

    for a in answers_payload:
        diff = str(a.get("difficulty", "easy"))
        correct_idx = a.get("correctOptionIndex")
        sel_idx = a.get("selectedOptionIndex")
        is_correct = (sel_idx is not None) and (sel_idx == correct_idx)

        pts = POINTS_MAP.get(diff, 1)
        scoreMax += pts
        if is_correct:
            scoreTotal += pts

        if diff == "easy":
            easyMax += 1
            if is_correct:
                easy += 1
        elif diff == "intermediate":
            intermediateMax += 1
            if is_correct:
                intermediate += 1
        elif diff in ["intermediate_advanced", "intermediate+", "intermediate advanced"]:
            intermediateAdvancedMax += 1
            if is_correct:
                intermediateAdvanced += 1
        else:
            advancedMax += 1
            if is_correct:
                advanced += 1

        for s in (a.get("targetSkills") or []):
            key = str(s).strip()
            if not key:
                continue
            if is_correct:
                skill_correct[key] = skill_correct.get(key, 0) + 1
            else:
                skill_incorrect[key] = skill_incorrect.get(key, 0) + 1

    strengths = [k for k, _ in sorted(skill_correct.items(), key=lambda x: x[1], reverse=True)][:6]
    skill_gaps = [k for k, _ in sorted(skill_incorrect.items(), key=lambda x: x[1], reverse=True)][:6]

    percentage = 0 if scoreMax == 0 else int(round((scoreTotal / scoreMax) * 100))

    difficultyBreakdown = {
        "easy": {"score": easy, "max": easyMax},
        "intermediate": {"score": intermediate, "max": intermediateMax},
        "intermediateAdvanced": {"score": intermediateAdvanced, "max": intermediateAdvancedMax},
        "advanced": {"score": advanced, "max": advancedMax},
    }

    return {
        "totalScore": scoreTotal,
        "percentage": percentage,
        "easy": easy,
        "intermediate": intermediate,
        "intermediateAdvanced": intermediateAdvanced,
        "advanced": advanced,
        "strengths": strengths,
        "skillGaps": skill_gaps,
        "difficultyBreakdown": difficultyBreakdown,
    }

