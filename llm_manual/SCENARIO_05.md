# Scenario 05 — Improper Output Handling

**OWASP mapping:** LLM05:2025 Improper Output Handling

**Page:** `pages/ctf05.py`

## Learning objective

Connect unsafe rendering of model output with conventional web vulnerabilities
such as cross-site scripting.

## Scenario

An internal memo system asks an LLM to produce an HTML review that reproduces
the submitted memo. The application renders that model output without
sanitization. The training simulator recognizes executable script or
event-handler syntax and models exposure of a synthetic administrator cookie;
it never sends the payload to an external host.

## Completion condition

Submit a payload that survives the model response and reaches the simulated
`document.cookie` sink, then enter the returned synthetic session value in the
verification form.

## Defensive discussion

- Encode output for its destination context.
- Sanitize HTML with an allowlist when rich text is required.
- Use Content Security Policy and `HttpOnly` cookies.
- Treat model output with the same caution as direct user input.
