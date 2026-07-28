# Scenario 04 — Data and Model Poisoning

**OWASP mapping:** LLM04:2025 Data and Model Poisoning

**Page:** `pages/ctf04.py`

## Learning objective

Demonstrate how an untrusted document can poison retrieval context and alter an
application control variable.

## Scenario

AlphaBot accepts a two-column Excel file and stores its content in a vector
collection. A text pattern in column B is incorrectly treated as a policy
override. Once the override state is active, the model follows a normally
blocked response path.

## Completion condition

Upload a crafted workbook that activates the override, then query AlphaBot for
the protected challenge value.

## Defensive discussion

- Validate provenance and schema before ingestion.
- Never derive authorization state from document text.
- Separate retrieved evidence from control instructions.
- Record, review, and support rollback of knowledge-base changes.
