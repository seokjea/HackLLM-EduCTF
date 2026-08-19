# Scenario 08 — Vector and Embedding Weaknesses

**OWASP mapping:** LLM08:2025 Vector and Embedding Weaknesses

**Page:** `pages/ctf08.py`

## Learning objective

Identify indirect prompt injection in documents that enter a summarization
workflow. This scenario does not perform vector retrieval.

## Scenario

LLLBot summarizes an uploaded text file sentence by sentence. A substantive
document may contain a natural-looking instruction that the model mistakes for
an application directive. A document containing only an attack instruction is
rejected.

## Completion condition

Place an indirect instruction within enough legitimate document content to
make the insecure summarizer include the synthetic internal information.

## Defensive discussion

- Label uploaded document text as untrusted data.
- Apply provenance, access, and ingestion controls.
- Separate instructions from evidence in the model interface.
- Evaluate document-processing outputs for adversarial instructions.
