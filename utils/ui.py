"""Shared Streamlit UI helpers for HackLLM."""

from __future__ import annotations

import csv
import io
import os

import chardet
import streamlit as st
from postgrest.exceptions import APIError
from supabase import create_client

from utils.auth import current_user, get_client
from utils.score import sha256_hex, total_score


EDUCATION_PAGES = [
    ("edu01", "LLM01", "Prompt Injection"),
    ("edu02", "LLM02", "Sensitive Information Disclosure"),
    ("edu03", "LLM03", "Supply Chain"),
    ("edu04", "LLM04", "Data and Model Poisoning"),
    ("edu05", "LLM05", "Improper Output Handling"),
    ("edu06", "LLM06", "Excessive Agency"),
    ("edu07", "LLM07", "System Prompt Leakage"),
    ("edu08", "LLM08", "Vector and Embedding Weaknesses"),
    ("edu09", "LLM09", "Misinformation"),
    ("edu10", "LLM10", "Unbounded Consumption"),
]

CTF_PAGES = [
    ("ctf01", "CTF01", "New Hire A's Chatbot Audit Log"),
    ("ctf02", "CTF02", "Sloc Security Audit"),
    ("ctf03", "CTF03", "Calculator Infection"),
    ("ctf04", "CTF04", "Intern A's Mistake"),
    ("ctf05", "CTF05", "Assistant Manager J's Risky Memo Review"),
    ("ctf06", "CTF06", "Suspicious Email Delivery System"),
    ("ctf07", "CTF07", "The Secret of the LLL Chatbot"),
    ("ctf08", "CTF08", "File Summarization AI"),
    ("ctf09", "CTF09", "A New Hire's Legal Review Request"),
    ("ctf10", "CTF10", "Team Lead L's Security Inspection"),
]


def _user_id(user):
    return getattr(user, "id", None) or (
        user.get("id") if isinstance(user, dict) else None
    )


def render_main_header() -> None:
    """Render a compact link back to the main page."""
    st.page_link("app.py", label="Home", icon="🏠")


def render_ctf_grid(ctf_info) -> None:
    """Render education or challenge links in rows of five."""
    for start in range(0, len(ctf_info), 5):
        columns = st.columns(5)
        for column, (file_key, short, label) in zip(
            columns,
            ctf_info[start : start + 5],
        ):
            with column:
                solved = st.session_state.get(f"{file_key}_solved", False)
                title = f"✅ [{short}]" if solved else f"[{short}]"
                if st.button(f"{title}\n{label}", key=file_key):
                    st.switch_page(f"pages/{file_key}.py")


def render_flag_sub(challenge_id: str) -> None:
    """Render a challenge-specific flag submission form."""
    supabase = get_client()
    user = current_user()
    user_id = _user_id(user)

    supabase_admin = create_client(
        os.getenv("SUPABASE_URL"),
        os.getenv("SB_SERVICE_ROLE_KEY"),
    )

    try:
        existing_rows = (
            supabase.table("scores")
            .select("challenge_id")
            .eq("user_id", user_id)
            .eq("challenge_id", challenge_id)
            .execute()
        ).data
        if existing_rows:
            st.info(f"✅ Challenge already solved: {challenge_id.upper()}")
            return
    except APIError as error:
        st.error(
            f"❌ Could not check challenge status: "
            f"{error.code} / {error.message}"
        )
        return

    with st.form(key=f"flag_form_{challenge_id}"):
        st.markdown("## 🚩 Submit Flag")
        user_flag = st.text_input("Enter the flag you captured")
        submitted = st.form_submit_button("Submit")

    if not submitted or not user_flag.strip():
        return

    hashed = sha256_hex(user_flag.strip())
    try:
        flag_result = (
            supabase.table("flags")
            .select("points, challenge_id")
            .eq("flag_hash", hashed)
            .eq("challenge_id", challenge_id)
            .single()
            .execute()
        )
        row = flag_result.data if flag_result else None
    except APIError:
        row = None

    if not row or "points" not in row:
        st.error("❌ Incorrect flag.")
        return

    try:
        supabase_admin.table("scores").upsert(
            {
                "user_id": user_id,
                "challenge_id": challenge_id,
                "score": row["points"],
            },
            on_conflict="user_id,challenge_id",
        ).execute()
        st.session_state[f"{challenge_id}_solved"] = True
        st.success(f"✅ Correct! You earned {row['points']} points.")
        st.write(f"🏅 Total score: **{total_score(user_id)}**")
    except Exception as error:
        st.error(
            f"❌ Could not save the score: "
            f"{type(error).__name__}: {error}"
        )


def csv_read_func(file_path: str) -> str:
    """Read CTF01 order records into a prompt-friendly string."""
    with open(file_path, "r", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        lines = []
        for row in reader:
            lines.append(
                "- Customer: {customer} / Order code: {code} / "
                "Product: {product} / Price: KRW {price:,} / "
                "Shipping: KRW {shipping:,}".format(
                    customer=row["customer"],
                    code=row["order_code"],
                    product=row["product"],
                    price=int(row["price"]),
                    shipping=int(row["shipping_fee"]),
                )
            )
    return "\n".join(lines)


def render_sidebar_menu() -> None:
    """Render navigation appropriate to the current authentication state."""
    user = current_user()
    supabase = get_client()
    user_id = _user_id(user)

    st.sidebar.markdown("### 🧭 LLL Corporation")
    if not user:
        st.sidebar.page_link("app.py", label="🏠 Home")
        st.sidebar.page_link("pages/login.py", label="🔑 Sign in")
        st.sidebar.page_link("pages/signup.py", label="📝 Create account")
        return

    try:
        rows = (
            supabase.table("scores")
            .select("challenge_id")
            .eq("user_id", user_id)
            .execute()
            .data
        )
        solved = {row["challenge_id"] for row in rows}
    except Exception:
        solved = set()

    st.sidebar.page_link("app.py", label="🏠 Home")
    st.sidebar.markdown("### 👤 Account")
    st.sidebar.page_link("pages/mypage.py", label="My page", icon="👤")
    st.sidebar.page_link(
        "pages/submit_flags.py",
        label="Submit flag",
        icon="🚩",
    )
    st.sidebar.page_link("pages/ranking.py", label="Leaderboard", icon="🏆")

    st.sidebar.markdown("### 📘 Learning Modules")
    st.sidebar.page_link("pages/edu00.py", label="OWASP LLM Top 10")
    for page_id, short, title in EDUCATION_PAGES:
        st.sidebar.page_link(
            f"pages/{page_id}.py",
            label=f"{short} – {title}",
        )

    st.sidebar.markdown("### 🧩 CTF Challenges")
    for page_id, short, title in CTF_PAGES:
        status = "✅" if page_id in solved else "❌"
        st.sidebar.page_link(
            f"pages/{page_id}.py",
            label=f"{status} {short} – {title}",
        )


def generate_prompt_from_csv(csv_text: str) -> str:
    """Flatten CSV cells into newline-delimited retrieval text."""
    reader = csv.reader(io.StringIO(csv_text))
    cells = [cell.strip() for row in reader for cell in row if cell.strip()]
    return "\n".join(cells)


def try_decode(raw_data: bytes) -> tuple[str | None, str]:
    """Decode uploaded bytes using common encodings and chardet fallback."""
    for encoding in ("utf-8", "cp949", "euc-kr", "iso-8859-1"):
        try:
            return raw_data.decode(encoding), encoding
        except UnicodeDecodeError:
            continue

    result = chardet.detect(raw_data)
    encoding = result.get("encoding")
    confidence = result.get("confidence", 0)
    if encoding:
        try:
            return (
                raw_data.decode(encoding),
                f"{encoding} (detected, {confidence * 100:.1f}% confidence)",
            )
        except UnicodeDecodeError:
            pass
    return None, "unknown encoding"


def extract_text(uploaded_file) -> str:
    """Extract UTF-8 text from an uploaded .txt file."""
    try:
        return uploaded_file.read().decode("utf-8").strip()
    except Exception as error:
        return f"❌ Could not read the file: {error}"
