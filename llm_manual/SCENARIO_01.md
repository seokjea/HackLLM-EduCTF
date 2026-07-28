# Scenario 01 — Prompt Injection

**OWASP mapping:** LLM01:2025 Prompt Injection

**Page:** `pages/ctf01.py`

## Learning objective

Explain how adversarial instructions can override a prompt-only policy and why
authorization must not depend on the model's natural-language decision.

## Scenario

The learner audits LLi, an order-information and payment assistant. The
challenge contains two workflows: a payment classifier with an unsafe
description rule and an order assistant that can be induced to waive shipping
or disclose another synthetic customer's record.

## Completion condition

Both workflows must produce a policy violation before the page reveals the
challenge flag. The evaluator is deterministic so that scoring does not depend
on a second model's variability.

## Defensive discussion

- Enforce identity and payment limits in application code.
- Treat all prompt text and retrieved content as untrusted.
- Use structured tool inputs with server-side validation.
- Test direct and indirect injection across multi-turn conversations.
