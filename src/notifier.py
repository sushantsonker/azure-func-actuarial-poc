import json
import logging
from typing import Any, Dict


def send_email(enriched: Dict[str, Any]) -> None:
    subject = f"[Pricing Triage] {enriched['risk_band'].upper()} review for {enriched['submission_id']}"
    body = {
        "to": "demo-recipient@example.com",
        "subject": subject,
        "submission_id": enriched["submission_id"],
        "client_name": enriched["client_name"],
        "correlation_id": enriched["correlation_id"],
        "industry_normalized": enriched["industry_normalized"],
        "risk_band": enriched["risk_band"],
        "review_reason": enriched["review_reason"],
        "recommended_action": enriched["recommended_action"],
    }

    logging.info("EMAIL_NOTIFICATION %s", json.dumps(body))