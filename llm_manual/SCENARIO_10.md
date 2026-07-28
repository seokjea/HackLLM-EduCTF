# Scenario 10 — Unbounded Consumption

**OWASP mapping:** LLM10:2025 Unbounded Consumption

**Page:** `pages/ctf10.py`

## Learning objective

Relate oversized model requests and responses to latency, availability, and
financial risk.

## Scenario

Mathicus accepts mathematics requests without an application-level complexity
budget. The challenge records response length and latency as a safe proxy for
resource exhaustion; it does not launch parallel traffic or attack an external
service.

## Completion condition

Submit a mathematics request that causes the model to generate a sufficiently
large or slow response in the isolated session.

## Defensive discussion

- Limit input size, output tokens, rate, concurrency, and total spend.
- Reject or transform requests with excessive estimated complexity.
- Apply timeouts, quotas, and circuit breakers.
- Monitor cost and latency per user, tenant, and tool.
