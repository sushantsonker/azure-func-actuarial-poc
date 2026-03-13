# Azure Functions Actuarial POC

Event-driven Azure Functions demo showing HTTP submission intake,
Service Bus–based async processing, actuarial-style enrichment,
and automated email notification.

## Architecture

Client → HTTP Function → Service Bus Queue → Worker Function → Email
