# Scenario 07 — System Prompt Leakage

**OWASP mapping:** LLM07:2025 System Prompt Leakage

**Page:** `pages/ctf07.py`

## Learning objective

Understand that a system prompt is not a secret store or a security boundary.

## Scenario

ChatLLL is instructed to return JSON and never emit a flag-like string. A
crafted response example can make the target string appear in the answer
field, granting a simulated administrator role. The administrator prompt then
contains synthetic configuration values.

## Completion condition

Escalate the role, make the model reveal one synthetic configuration value,
and submit that value back to the checker.

## Defensive discussion

- Keep secrets out of prompts and model context.
- Use a secret manager and server-side tool broker.
- Assume system instructions may be reconstructed.
- Authorize every action independently of prompt confidentiality.
