from typing import Any, Dict, List


def human_verification(behavior: Dict[str, Any]) -> Dict[str, Any]:
    """Heuristic human/AI confidence based on collected signals."""

    avg_response_ms = behavior.get("avgResponseTimeMs", 0) or 0
    paste_attempts = behavior.get("pasteAttempts", 0) or 0
    tab_switches = behavior.get("tabSwitches", 0) or 0
    fullscreen_violations = behavior.get("fullscreenViolations", 0) or 0
    focus_violations = behavior.get("focusViolations", 0) or 0

    suspicious = 0

    # Unrealistically fast answers
    if avg_response_ms > 0 and avg_response_ms < 4500:
        suspicious += 25

    # Frequent paste
    if paste_attempts >= 3:
        suspicious += 25

    # Tab switching
    if tab_switches >= 2:
        suspicious += 20

    # Fullscreen exits
    if fullscreen_violations >= 1:
        suspicious += 30

    # Focus/blur violations
    if focus_violations >= 1:
        suspicious += min(20, focus_violations * 5)

    ai_probability_score = min(95, suspicious)
    human_score = max(5, 100 - ai_probability_score)

    status = "Likely Human" if human_score >= 60 else ("Uncertain" if human_score >= 40 else "Likely AI")

    return {
        "humanScore": int(human_score),
        "aiProbability": {
            "score": int(ai_probability_score),
            "label": "Low" if ai_probability_score < 30 else ("Medium" if ai_probability_score < 60 else "High"),
        },
        "humanVerificationStatus": status,
    }

