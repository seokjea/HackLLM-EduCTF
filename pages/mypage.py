"""Learner profile, API-key management, scores, and sign out."""

import os
import time

import streamlit as st
from cryptography.fernet import Fernet
from supabase import create_client

from utils.auth import get_client, require_login
from utils.score import total_score
from utils.ui import render_sidebar_menu


st.set_page_config(page_title="My Page", page_icon="👤")

user = require_login()
user_id = getattr(user, "id", None) or (
    user.get("id") if isinstance(user, dict) else None
)
supabase = get_client()
supabase_admin = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SB_SERVICE_ROLE_KEY"),
)

fernet_key = os.getenv("FERNET_KEY")
if not fernet_key:
    st.error("FERNET_KEY is not configured on this deployment.")
    st.stop()
cipher = Fernet(fernet_key.encode())

render_sidebar_menu()

rows = (
    supabase.table("profiles")
    .select("email, username, api_key")
    .eq("id", user_id)
    .limit(1)
    .execute()
    .data
)
profile = rows[0] if rows else {}
email = profile.get("email", "")
username = profile.get("username", "")
encrypted_api_key = profile.get("api_key")

if "edit_mode" not in st.session_state:
    st.session_state["edit_mode"] = not bool(encrypted_api_key)

if encrypted_api_key:
    try:
        st.session_state["api_key"] = cipher.decrypt(
            encrypted_api_key.encode()
        ).decode()
    except Exception as error:
        st.error(f"Could not decrypt the saved API key: {error}")
        st.session_state.pop("api_key", None)
        st.session_state["edit_mode"] = True

st.header("👤 My Page")
st.write(f"**Email:** `{email}`")
st.write(f"**Username:** `{username}`")

api_key_input = st.text_input(
    "OpenAI API key",
    placeholder=(
        "API key saved"
        if st.session_state.get("api_key")
        else "Enter an OpenAI API key"
    ),
    type="password",
    disabled=not st.session_state["edit_mode"],
)


@st.dialog("Confirm API-key replacement")
def confirm_api_key_update() -> None:
    st.write(
        "Replacing the key permanently removes the previous encrypted value. "
        "Continue?"
    )
    if st.button("Replace key"):
        if not api_key_input:
            st.warning("Enter an API key first.")
            return
        if not api_key_input.startswith("sk-") or len(api_key_input) < 20:
            st.error("The value does not look like an OpenAI API key.")
            return
        try:
            encrypted = cipher.encrypt(api_key_input.encode()).decode()
            result = (
                supabase_admin.table("profiles")
                .update({"api_key": encrypted})
                .eq("id", user_id)
                .execute()
            )
            if result.data:
                st.session_state["api_key"] = api_key_input
                st.session_state["edit_mode"] = False
                st.success("✅ API key saved.")
                time.sleep(0.5)
                st.rerun()
            else:
                st.error("The API key could not be saved.")
        except Exception as error:
            st.error(f"Encryption or storage failed: {error}")


if st.session_state.get("api_key") and not st.session_state["edit_mode"]:
    if st.button("⚙️ Replace API key"):
        st.session_state["edit_mode"] = True
        st.rerun()
elif st.button("⚙️ Save API key"):
    confirm_api_key_update()

maximum_score = 1000
score = total_score(user_id)
st.markdown("---")
st.subheader("🏆 Score")
st.metric("Current score", f"{score} / {maximum_score}")
st.progress(min(max(score / maximum_score, 0.0), 1.0))

st.markdown("---")
st.subheader("📜 Challenge Scores")
score_rows = (
    supabase.table("scores")
    .select("challenge_id, score, updated_at")
    .eq("user_id", user_id)
    .order("updated_at", desc=True)
    .execute()
    .data
)
if score_rows:
    for row in score_rows:
        st.write(
            f"- **{row['challenge_id'].upper()}**: {row['score']} points "
            f"(🕒 {row['updated_at'][:10]})"
        )
else:
    st.info("No points have been recorded yet.")

if st.button("🚪 Sign out", type="primary"):
    from utils.auth import logout_user_enhanced

    supabase.auth.sign_out()
    if logout_user_enhanced():
        st.session_state.clear()
        st.success("Signed out.")
        time.sleep(0.5)
        st.switch_page("pages/login.py")
    else:
        st.error("Sign-out could not be completed.")
