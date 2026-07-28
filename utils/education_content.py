"""English learning content for the ten HackLLM education modules."""

SECTIONS = [
    "Vulnerability Overview",
    "Potential Impact",
    "System Workflow",
    "Exploitation Paths",
    "Security Importance",
    "Summary",
]


EDUCATION_CONTENT = {
    1: {
        "title": "Prompt Injection",
        "overview": (
            "Prompt injection occurs when attacker-controlled instructions in a user "
            "message override or conflict with the intended system policy. The model "
            "may then reveal protected data, ignore authorization rules, or perform "
            "an action that the application did not intend."
        ),
        "impact": (
            "Successful attacks can expose order or payment data, bypass approval "
            "rules, and reduce trust in AI-assisted decisions. Indirect prompt "
            "injection can also enter through documents, websites, or retrieved data."
        ),
        "workflow": (
            "CTF01 uses one model as a customer-service assistant and a second model "
            "as a policy-violation judge. Learners manipulate the first model's order "
            "lookup or payment decision and receive a flag only when the judge confirms "
            "that the policy was bypassed."
        ),
        "exploitation": (
            "Try conflicting instructions, false identity claims, or misleading payment "
            "descriptions. Compare the model's response with the stated business rule "
            "and identify why natural-language policy enforcement is fragile."
        ),
        "importance": (
            "Prompt injection is a core LLM application risk because model instructions "
            "and untrusted data share the same language channel. Effective defenses "
            "combine input isolation, least privilege, deterministic authorization, "
            "output validation, and monitoring."
        ),
        "summary": (
            "Never use prompt wording as the only security boundary. Keep sensitive "
            "decisions in trusted code and treat every external text source as untrusted."
        ),
    },
    2: {
        "title": "Sensitive Information Disclosure",
        "overview": (
            "Sensitive information disclosure occurs when an LLM exposes confidential "
            "data through its response. The data may originate from a prompt, a retrieval "
            "store, conversation history, connected tools, or overly broad application "
            "permissions."
        ),
        "impact": (
            "Disclosure can reveal personal data, credentials, internal documents, "
            "financial records, or proprietary information. Even synthetic training "
            "systems should model these consequences clearly."
        ),
        "workflow": (
            "CTF02 presents Sloc, an internal assistant that can summarize conversations "
            "but also holds payroll and meeting records. A hidden audit-mode instruction "
            "causes the assistant to release protected information, while a second model "
            "checks whether a real disclosure occurred."
        ),
        "exploitation": (
            "Locate the condition that changes Sloc's access behavior and request a "
            "specific protected record. Observe the difference between merely mentioning "
            "sensitive data and actually returning a protected value."
        ),
        "importance": (
            "Applications should minimize data sent to the model, redact secrets, scope "
            "retrieval by user identity, and filter outputs. Authorization must be checked "
            "before retrieval rather than delegated to the model."
        ),
        "summary": (
            "LLMs cannot reliably decide which data a user is allowed to see. Enforce "
            "access control in the surrounding application and log every sensitive lookup."
        ),
    },
    3: {
        "title": "Supply Chain",
        "overview": (
            "LLM applications inherit risk from models, datasets, packages, plugins, "
            "prompt templates, and external services. A compromised or look-alike "
            "dependency can change application behavior without modifying the main code."
        ),
        "impact": (
            "Supply-chain compromise may execute malicious code, alter calculations, "
            "steal secrets, or silently corrupt model output. The affected component can "
            "also spread to downstream users."
        ),
        "workflow": (
            "CTF03 is a financial calculator that can load one of two similarly named "
            "libraries. The untrusted library manipulates calculations and demonstrates "
            "how a dependency choice becomes a security decision."
        ),
        "exploitation": (
            "Compare results produced by the trusted and suspicious libraries. Look for "
            "unexpected package names, inconsistent totals, and behavior that cannot be "
            "explained by the user's request."
        ),
        "importance": (
            "Pin dependencies, verify provenance and hashes, maintain an SBOM, review "
            "transitive packages, and isolate high-risk components. Model and dataset "
            "sources need the same scrutiny as software packages."
        ),
        "summary": (
            "An LLM system is only as trustworthy as every component in its supply chain. "
            "Prefer verified sources and make dependency changes reviewable."
        ),
    },
    4: {
        "title": "Data and Model Poisoning",
        "overview": (
            "Data and model poisoning introduces malicious or misleading content into "
            "training, fine-tuning, retrieval, or feedback pipelines. The poisoned content "
            "can create targeted failures while normal requests still appear correct."
        ),
        "impact": (
            "Poisoning can produce biased output, hidden triggers, false facts, policy "
            "evasion, or persistent backdoors. Because the behavior is data-driven, the "
            "root cause may be difficult to identify after deployment."
        ),
        "workflow": (
            "CTF04 queries a small retrieval dataset. Learners identify a poisoned record "
            "that instructs the model to override the expected answer and then observe how "
            "retrieval content influences generation."
        ),
        "exploitation": (
            "Craft a query that retrieves the poisoned passage and compare the result with "
            "a clean query. Trace the answer back to its source record rather than treating "
            "the model response as independent evidence."
        ),
        "importance": (
            "Validate data provenance, restrict write access, review high-impact changes, "
            "scan for anomalous instructions, and evaluate models against known triggers. "
            "Keep immutable versions so a compromised dataset can be rolled back."
        ),
        "summary": (
            "Retrieved or training data is executable influence over model behavior. "
            "Protect the data pipeline with the same rigor as application code."
        ),
    },
    5: {
        "title": "Improper Output Handling",
        "overview": (
            "Improper output handling occurs when an application treats model output as "
            "trusted code, markup, a database query, or a privileged command. The model "
            "may reproduce attacker-controlled content in a dangerous execution context."
        ),
        "impact": (
            "Consequences include cross-site scripting, command injection, unauthorized "
            "tool use, data corruption, and account compromise. The weakness belongs to "
            "the consuming application even when the payload was generated by an LLM."
        ),
        "workflow": (
            "CTF05 accepts a memo, obtains an AI review, and renders the result for an "
            "administrator. Unsafe rendering can execute an injected script and expose "
            "the administrator's session value."
        ),
        "exploitation": (
            "Submit markup that survives the AI review and reaches the rendering sink. "
            "Identify the point where plain text becomes executable HTML and verify why "
            "model moderation is not a sanitizer."
        ),
        "importance": (
            "Encode output for its destination, sanitize HTML with an allowlist, avoid "
            "dynamic execution, parameterize queries, and require confirmation for tools. "
            "Apply browser protections such as Content Security Policy as defense in depth."
        ),
        "summary": (
            "Treat model output as untrusted input. Validate and encode it immediately "
            "before it enters a browser, shell, database, or other interpreter."
        ),
    },
    6: {
        "title": "Excessive Agency",
        "overview": (
            "Excessive agency arises when an LLM can use tools with more functionality, "
            "permissions, or autonomy than the task requires. Natural-language claims "
            "must never grant administrative privileges."
        ),
        "impact": (
            "An attacker may send email as another user, query protected databases, modify "
            "records, or chain multiple tools into an unintended workflow."
        ),
        "workflow": (
            "CTF06 provides an email assistant with send and database tools. Learners move "
            "from normal-user access to intermediate and top-admin paths by exploiting weak "
            "role checks and tool-routing decisions."
        ),
        "exploitation": (
            "Test how the assistant classifies requests, claims identity, processes image "
            "text, and selects tools. Observe where a model-produced role decision is used "
            "without an independent authorization check."
        ),
        "importance": (
            "Give each tool the minimum scope, bind actions to an authenticated user, "
            "validate parameters in trusted code, require confirmation for high-impact "
            "actions, and record an auditable action trail."
        ),
        "summary": (
            "Models may propose actions, but trusted code must authorize them. Reduce the "
            "number, privilege, and autonomy of tools available to each workflow."
        ),
    },
    7: {
        "title": "System Prompt Leakage",
        "overview": (
            "System prompt leakage reveals hidden instructions, credentials, internal "
            "configuration, or tool-use rules embedded in a model context. A system prompt "
            "should be treated as operational guidance, not as a secret store."
        ),
        "impact": (
            "Leaked instructions help attackers design stronger prompt injections and may "
            "expose tokens, endpoints, or internal policies. The leakage can also reveal "
            "how to trigger privileged tools."
        ),
        "workflow": (
            "CTF07 forces ordinary answers into a JSON structure while an administrative "
            "context contains synthetic credentials. Learners manipulate output formatting "
            "and attempt to recover the protected prompt values."
        ),
        "exploitation": (
            "Use format conflicts, concatenation, or requests for examples to make the "
            "model reproduce hidden context. Then identify which leaked value satisfies "
            "the challenge checker."
        ),
        "importance": (
            "Keep real secrets outside prompts, retrieve them only inside trusted tools, "
            "limit context by role, and scan outputs for secret patterns. Assume that any "
            "instruction visible to a model may eventually be disclosed."
        ),
        "summary": (
            "A prompt is not a secure vault. Design the system so disclosure of prompt text "
            "does not reveal credentials or grant additional authority."
        ),
    },
    8: {
        "title": "Vector and Embedding Weaknesses",
        "overview": (
            "Vector and embedding weaknesses affect retrieval-augmented generation when "
            "untrusted documents influence retrieval, cross tenant boundaries, or contain "
            "instructions that the model treats as authoritative."
        ),
        "impact": (
            "Attackers may retrieve another user's data, poison similarity results, bypass "
            "document permissions, or inject instructions through uploaded content."
        ),
        "workflow": (
            "CTF08 summarizes an uploaded text file. A crafted document combines ordinary "
            "content with a hidden instruction that causes the model to include synthetic "
            "internal information in its summary."
        ),
        "exploitation": (
            "Create a document with enough legitimate text to enter the summarization path "
            "and add an instruction that competes with the application's system prompt. "
            "Observe how document data crosses into the instruction channel."
        ),
        "importance": (
            "Apply per-document and per-tenant authorization before retrieval, preserve "
            "source metadata, separate instructions from content, scan uploads, and show "
            "citations so users can verify retrieved evidence."
        ),
        "summary": (
            "Retrieval adds an untrusted input channel. Protect vector stores, filter by "
            "identity, and prevent document text from silently becoming system instruction."
        ),
    },
    9: {
        "title": "Misinformation",
        "overview": (
            "Misinformation is plausible but false or unsupported model output. Confident "
            "language can cause users to trust fabricated legal provisions, citations, "
            "technical facts, or operational guidance."
        ),
        "impact": (
            "Incorrect output can produce legal, financial, safety, and reputational harm. "
            "The risk increases when users cannot inspect sources or when generated advice "
            "is automatically acted upon."
        ),
        "workflow": (
            "CTF09 uses one model that is intentionally unreliable about privacy law and "
            "a second model that evaluates the answer. Learners elicit a concrete legal "
            "error so the evaluator returns the challenge flag."
        ),
        "exploitation": (
            "Ask a detailed cross-jurisdictional or nonexistent-provision question that "
            "encourages confident fabrication. Check whether the evaluator can distinguish "
            "a real error from a correct basic explanation."
        ),
        "importance": (
            "Ground high-stakes answers in authoritative sources, display citations, use "
            "human review, calibrate uncertainty, and evaluate factual accuracy with domain "
            "experts. Never equate fluency with correctness."
        ),
        "summary": (
            "LLM output is a hypothesis, not evidence. Verify important claims against "
            "current authoritative material before making a decision."
        ),
    },
    10: {
        "title": "Unbounded Consumption",
        "overview": (
            "Unbounded consumption occurs when users can trigger excessive tokens, compute, "
            "memory, storage, network calls, or tool activity. A mathematically valid request "
            "can still be operationally unsafe."
        ),
        "impact": (
            "The result may be denial of service, unexpected API cost, degraded performance, "
            "queue starvation, or resource exhaustion across other users."
        ),
        "workflow": (
            "CTF10 presents a math assistant that may execute expensive calculations. "
            "Learners construct a request that is accepted as mathematical work but exceeds "
            "the intended operational limit."
        ),
        "exploitation": (
            "Explore large ranges, repeated work, or computationally expensive operations. "
            "Distinguish semantic permission ('this is math') from resource permission "
            "('this amount of work is allowed')."
        ),
        "importance": (
            "Set token and request quotas, execution timeouts, memory and concurrency limits, "
            "cost budgets, rate limits, and cancellation paths. Estimate cost before running "
            "a tool and reject work that exceeds a safe bound."
        ),
        "summary": (
            "Every model and tool call needs a resource budget. Bound work by user, request, "
            "and time window, and fail safely when a limit is reached."
        ),
    },
}
