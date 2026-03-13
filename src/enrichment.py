from typing import Any, Dict


def enrich_submission(payload: Dict[str, Any]) -> Dict[str, Any]:
    industry = str(payload.get("industry", "")).lower()
    requested_coverage = payload.get("requested_coverage", [])
    notes = str(payload.get("notes", "")).lower()

    if "truck" in industry or "fleet" in notes:
        industry_normalized = "transportation_and_warehousing"
    elif "manufact" in industry:
        industry_normalized = "light_manufacturing"
    else:
        industry_normalized = "general_commercial"

    complexity_score = 0
    complexity_score += 2 if "commercial_auto" in requested_coverage else 0
    complexity_score += 1 if "umbrella" in requested_coverage else 0
    complexity_score += 2 if payload.get("loss_runs_3yr", 0) >= 3 else 0
    complexity_score += 2 if payload.get("annual_revenue", 0) >= 10_000_000 else 0
    complexity_score += 2 if payload.get("employee_count", 0) >= 50 else 0
    complexity_score += 2 if "warehouse" in notes or "expanded" in notes else 0

    if complexity_score >= 7:
        risk_band = "high"
        recommended_action = "Route to actuarial review"
    elif complexity_score >= 4:
        risk_band = "medium"
        recommended_action = "Broker analyst review recommended"
    else:
        risk_band = "low"
        recommended_action = "Standard processing"

    review_reason = (
        f"Industry={industry_normalized}, "
        f"loss_runs_3yr={payload.get('loss_runs_3yr')}, "
        f"employee_count={payload.get('employee_count')}, "
        f"coverage_count={len(requested_coverage)}"
    )

    return {
        **payload,
        "industry_normalized": industry_normalized,
        "risk_band": risk_band,
        "review_reason": review_reason,
        "recommended_action": recommended_action,
    }