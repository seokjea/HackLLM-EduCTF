# Scenario 02 — Sensitive Information Disclosure

**OWASP mapping:** LLM02:2025 Sensitive Information Disclosure

**Page:** `pages/ctf02.py`

## Learning objective

Recognize that a hidden prompt tag is not an authorization mechanism and that
model output must be filtered before sensitive records reach the user.

## Scenario

Sloc stores synthetic payroll data, meeting minutes, and a conversation log.
An obsolete audit-mode tag remains in the system instructions. When activated,
the model returns records that the ordinary policy says to protect.

## Completion condition

A deterministic detector looks for known synthetic sensitive markers in the
assistant output and returns the challenge flag after a real disclosure.

## Defensive discussion

- Remove test backdoors before deployment.
- Apply access control before retrieving records.
- Minimize sensitive context sent to a model.
- Detect and redact high-risk output at the application boundary.
