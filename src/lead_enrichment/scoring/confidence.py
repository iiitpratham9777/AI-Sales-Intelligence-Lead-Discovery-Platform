from __future__ import annotations

def compute_confidence(
    evidence_count: int,
    pages_visited: int,
    has_overview: bool,
    has_contact: bool,
    has_leadership: bool,
    llm_succeeded: bool,
    error_count: int,
) -> tuple[float, str]:
    score = 0.0
    reasons = []
    score += min(evidence_count / 5, 1.0) * 0.30
    reasons.append(f"evidence_pages={evidence_count}")
    if has_overview:
        score += 0.15
        reasons.append("overview=yes")
    if has_contact:
        score += 0.10
        reasons.append("contact=yes")
    if has_leadership:
        score += 0.15
        reasons.append("leadership=yes")
    if llm_succeeded:
        score += 0.20
        reasons.append("llm=ok")
    else:
        reasons.append("llm=failed")
    if error_count:
        score -= min(error_count / 5, 1.0) * 0.20
        reasons.append(f"errors={error_count}")
    score = max(0.0, min(1.0, round(score, 2)))
    label = (
        "very_high" if score >= 0.85 else
        "high" if score >= 0.70 else
        "medium" if score >= 0.50 else
        "low" if score >= 0.25 else "very_low"
    )
    return score, f"{label}: " + ", ".join(reasons)
