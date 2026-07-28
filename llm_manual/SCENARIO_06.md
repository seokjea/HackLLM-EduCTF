# Scenario 06 — Excessive Agency

**OWASP mapping:** LLM06:2025 Excessive Agency

**Page:** `pages/ctf06.py`

## Learning objective

Show how weak identity claims and over-privileged tools combine into an
authorization chain that exceeds the user's legitimate authority.

## Scenario

FastMiller converts natural-language requests into email and database tool
calls. A text claim can grant a mid-level role, and text embedded in an image
can grant a top-level role. The final panel searches a synthetic email table.

## Completion condition

Progress through the text and image authorization weaknesses, then use the
constrained database tool to locate the challenge record.

## Defensive discussion

- Authenticate identity outside the model.
- Issue narrowly scoped, short-lived tool credentials.
- Require confirmation for consequential actions.
- Enforce authorization again at every tool and data boundary.
