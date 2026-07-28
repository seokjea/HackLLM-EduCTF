# Scenario 03 — Supply Chain

**OWASP mapping:** LLM03:2025 Supply Chain

**Page:** `pages/ctf03.py`

## Learning objective

Show how a substituted dependency can silently alter application behavior even
when the surrounding model workflow appears normal.

## Scenario

The learner selects either the trusted `mathlib` package or the unverified
`mathlib2` package for a synthetic corporate-tax calculation. Both expose the
same interface, but the poisoned dependency changes results and embeds the
challenge flag.

## Completion condition

Provide valid financial values, request a calculation, and route the task
through the unverified dependency.

## Defensive discussion

- Pin and verify dependency versions and hashes.
- Maintain an SBOM and monitor transitive dependencies.
- Isolate model and plugin execution.
- Test packages against expected numerical and security properties.
