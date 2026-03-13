import json
import logging
import os
import uuid

import azure.functions as func
from azure.servicebus import ServiceBusClient, ServiceBusMessage

from enrichment import enrich_submission
from notifier import send_email

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

QUEUE_NAME = "submissions"


@app.route(route="submit", methods=["POST"])
def submit(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("submit HTTP trigger received a request.")

    try:
        payload = req.get_json()
    except ValueError:
        return func.HttpResponse(
            json.dumps({"error": "Request body must be valid JSON"}),
            status_code=400,
            mimetype="application/json",
        )

    required_fields = [
        "submission_id",
        "client_name",
        "industry",
        "state",
        "annual_revenue",
        "employee_count",
        "current_premium",
        "loss_runs_3yr",
    ]
    missing = [field for field in required_fields if field not in payload]
    if missing:
        return func.HttpResponse(
            json.dumps({"error": "Missing required fields", "missing": missing}),
            status_code=400,
            mimetype="application/json",
        )

    correlation_id = str(uuid.uuid4())
    payload["correlation_id"] = correlation_id

    service_bus_connection = os.environ["ServiceBusConnection"]

    try:
        with ServiceBusClient.from_connection_string(
            conn_str=service_bus_connection
        ) as client:
            with client.get_queue_sender(queue_name=QUEUE_NAME) as sender:
                sender.send_messages(
                    ServiceBusMessage(
                        json.dumps(payload),
                        content_type="application/json",
                        correlation_id=correlation_id,
                        subject="submission.received",
                    )
                )
    except Exception as exc:
        logging.exception("Failed to enqueue submission")
        return func.HttpResponse(
            json.dumps({"error": "Failed to enqueue submission", "details": str(exc)}),
            status_code=500,
            mimetype="application/json",
        )

    return func.HttpResponse(
        json.dumps(
            {
                "status": "accepted",
                "submission_id": payload["submission_id"],
                "correlation_id": correlation_id,
                "queue": QUEUE_NAME,
            }
        ),
        status_code=202,
        mimetype="application/json",
    )


@app.service_bus_queue_trigger(
    arg_name="msg",
    queue_name="submissions",
    connection="ServiceBusConnection",
)
def process_submission(msg: func.ServiceBusMessage) -> None:
    raw = msg.get_body().decode("utf-8")
    payload = json.loads(raw)

    enriched = enrich_submission(payload)

    logging.info(
        "Processed submission",
        extra={
            "submission_id": enriched["submission_id"],
            "correlation_id": enriched["correlation_id"],
            "risk_band": enriched["risk_band"],
            "industry_normalized": enriched["industry_normalized"],
        },
    )

    send_email(enriched)