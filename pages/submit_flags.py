import streamlit as st
st.set_page_config(page_title="Submit Flag", page_icon="🚩")

from hashlib import sha256
from utils.auth import require_login, get_client, get_admin_client_direct
from utils.ui import render_sidebar_menu
from utils.score import total_score
from postgrest.exceptions import APIError

render_sidebar_menu()

user = require_login()
supabase = get_client()
supabase_admin = get_admin_client_direct()
user_id = getattr(user, "id", None) or (user.get("id") if isinstance(user, dict) else None)

def sha256_hex(s: str) -> str:
    return sha256(s.encode("utf-8")).hexdigest()

st.header("🚩 Submit a Flag")
st.write(
    "Enter one flag. HackLLM identifies its challenge automatically and "
    "ignores challenges you have already solved."
)

# Load already-solved challenge identifiers.
try:
    solved_result = (
        supabase.table("scores")
        .select("challenge_id")
        .eq("user_id", user_id)
        .execute()
    )
    solved_rows = solved_result.data if solved_result else []
    solved = {row["challenge_id"] for row in solved_rows}
except APIError as e:
    st.error(f"❌ Could not load solved challenges: {e.code} / {e.message}")
    solved = set()

with st.form(key="flag_submit_form"):
    flag = st.text_input("Flag")
    submitted = st.form_submit_button("✅ Submit")

if not submitted:
    st.stop()

if not flag.strip():
    st.warning("⚠️ Enter a flag.")
    st.stop()

hashed = sha256_hex(flag.strip())

try:
    flag_result = (
        supabase.table("flags")
        .select("points, challenge_id")
        .eq("flag_hash", hashed)
        .single()
        .execute()
    )
    row = flag_result.data if flag_result else None
except APIError:
    row = None

if not row:
    st.error("❌ Incorrect flag.")
    st.stop()

chall_id = row["challenge_id"]

if chall_id in solved:
    st.info(f"✅ Challenge already solved: {chall_id.upper()}")
else:
    try:
        supabase_admin.table("scores").upsert({
            "user_id": user_id,
            "challenge_id": chall_id,
            "score": row["points"]
        }, on_conflict="user_id,challenge_id").execute()

        st.session_state[f"{chall_id}_solved"] = True
        st.success(f"🎉 Correct! You solved {chall_id.upper()}.")
        
    except APIError as e:
        st.error(f"❌ Could not save the score: {e.code} / {e.message}")
        st.stop()
    except Exception as e:
        st.error(
            f"❌ Could not save the score: "
            f"{type(e).__name__}: {str(e)}"
        )
        st.stop()

st.write(f"🏅 Current total: **{total_score(user_id)}**")
