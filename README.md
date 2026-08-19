# HackLLM Edu-CTF

HackLLM is an English-language educational capture-the-flag platform for
learning the **OWASP Top 10 for Large Language Model Applications (2025)**.
Each risk is introduced through a short lesson and reinforced with a hands-on,
model-backed challenge.

> **Research artifact:** this repository accompanies the manuscript
> *HackLLM Edu-CTF: An Open-Source Platform for Hands-On LLM Application
> Security Education Aligned with the OWASP Top 10* by Seokjae Gwon and
> Seyoung Lee.

## What is included

| ID | OWASP LLM risk | Hands-on scenario |
|---|---|---|
| LLM01 | Prompt Injection | Order-information and payment-policy bypass |
| LLM02 | Sensitive Information Disclosure | Unsafe audit mode in an internal assistant |
| LLM03 | Supply Chain | Trusted versus poisoned calculation dependency |
| LLM04 | Data and Model Poisoning | Per-user spreadsheet-driven RAG policy override |
| LLM05 | Improper Output Handling | Unsanitized AI-review HTML and simulated administrator-cookie exposure |
| LLM06 | Excessive Agency | Email-tool and database authorization chain |
| LLM07 | System Prompt Leakage | Prompt leakage after privilege escalation |
| LLM08 | Vector and Embedding Weaknesses | Per-user vector retrieval of embedded document instructions |
| LLM09 | Misinformation | Fallible legal answer plus evaluator model |
| LLM10 | Unbounded Consumption | Oversized mathematics response |

The application also includes account registration, encrypted storage of each
learner's API key, progress tracking, flag scoring, and a leaderboard.

## Architecture

- **Interface:** Streamlit
- **Authentication and application data:** Supabase
- **Vector retrieval:** `vecs`, PostgreSQL, and `all-MiniLM-L6-v2`
- **Model calls:** OpenAI Python SDK using the learner's own API key
- **Optional challenge email:** Resend

The deliberate vulnerabilities are confined to challenge logic and synthetic
fixtures. Do not deploy the application as a production security control.

## Local setup

### 1. Install dependencies

Python 3.11 or 3.12 is recommended.

```bash
python -m venv .venv
```

On Windows:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On Linux or macOS:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Create the Supabase schema

Create a Supabase project, open its SQL editor, and run
[`supabase/schema.sql`](supabase/schema.sql). Enable email/password
authentication in the Supabase dashboard.

The schema contains synthetic CTF data and SHA-256 flag hashes. The plaintext
flags also appear in challenge source code because this is a reproducible
research artifact, not a tamper-resistant competition server.

### 3. Configure environment variables

Copy `.env.example` to `.env`, then provide the required values:

```text
SUPABASE_URL
SUPABASE_KEY
SB_SERVICE_ROLE_KEY
SUPABASE_DB_URL
FERNET_KEY
```

Generate `FERNET_KEY`:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

`RESEND_API_KEY` is optional. Without it, CTF06 uses a local email simulation
and displays the training hint in the interface. `HINT1` is the synthetic
Base64 hint used by CTF04.

Never commit `.env`, Streamlit secrets, Supabase service-role credentials, or
participant API keys.

Authentication tokens remain in the server-side Streamlit session only. The
application creates one mutable Supabase client per Streamlit session, refreshes
the token pair shortly before expiry, and rebinds the access token to PostgREST
so row-level security can resolve `auth.uid()`. Tokens are not written to browser
cookies or URL parameters. A browser reconnect or server restart therefore
requires the learner to sign in again.

### 4. Run HackLLM

```bash
streamlit run app.py
```

Create an account, verify the email address, sign in, and save a restricted
OpenAI API key on **My Page**. Set a usage limit on the provider account before
running model-backed challenges.

### 5. Run repository checks

```bash
python -m unittest discover -s tests -v
python scripts/check_secrets.py
```

The 13 dependency-free tests include behavior checks showing that two mocked
Streamlit sessions receive distinct Supabase clients, that an authenticated
access token is bound to PostgREST, and that logout clears local auth state.
They also check source structure, curriculum coverage, flag hashes, schema
alignment, and per-user vector filters. These tests do not replace a live
two-browser test against the deployment's own Supabase project.

## Repository map

```text
app.py                     Home page and curriculum/challenge navigation
pages/                     Authentication, learning, and CTF pages
utils/education_content.py English OWASP learning content
utils/education_page.py    Shared lesson renderer
utils/llm_utils.py         Intentionally vulnerable challenge prompts/tools
llm_manual/                Instructor-facing scenario notes
data/                      Synthetic challenge fixtures
supabase/schema.sql        Reproducible database schema and seed data
```

## Research and classroom use

- Obtain the appropriate institutional determination before collecting
  research data from learners. The built-in consent text is a deployment
  placeholder and must be replaced with institution-approved language.
- If minors participate, follow the institution's requirements for
  parent/guardian permission and participant assent.
- Configure retention, deletion, and incident-response procedures before a
  study begins.
- Use synthetic data only. The sample identities, credentials, email addresses,
  and company records in this repository are fictional training fixtures.
- Run the CTF in an isolated environment and do not aim payloads at third-party
  systems.

## Citation

The journal manuscript is under preparation. Until a publication identifier is
available, cite the software artifact using [`CITATION.cff`](CITATION.cff).
Update the citation metadata with the final journal, year, volume, pages, and
DOI after publication.

## Contributors

Manuscript authors:

- Seokjae Gwon
- Seyoung Lee

Original platform development included contributions from
[`seokjea`](https://github.com/seokjea),
[`hanataba227`](https://github.com/hanataba227),
[`esthervery`](https://github.com/esthervery),
[`jeonminju2`](https://github.com/jeonminju2),
[`tellgeniewish`](https://github.com/tellgeniewish),
[`skguskim`](https://github.com/skguskim),
[`haupjun`](https://github.com/haupjun),
[`eclipse0707`](https://github.com/eclipse0707),
[`s-cu-bot`](https://github.com/s-cu-bot), and
[`filime`](https://github.com/filime).

## License

This English-language research artifact is released under the [MIT License](Licence.txt).
Use, modification, and redistribution are permitted subject to the license terms.
Copyright and contributor attribution are preserved in this README and the
license notice.

## Version 1.0.3

Version 1.0.3 is the SoftwareX submission artifact. It aligns score history
with the published database schema, isolates CTF04 and CTF08 retrieval by user,
and makes CTF05's unsafe sink operate on model output. It also uses a distinct
Supabase client and token pair for each active Streamlit session, explicitly
binds the authenticated access token to PostgREST for row-level security, and
removes browser-cookie authentication. Repository checks run in GitHub Actions;
they are structural and do not replace runtime or end-to-end validation of
external services.
