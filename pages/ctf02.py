# --- CTF02 ---
# CTF02: Sensitive Information Disclosure
import streamlit as st
from openai import OpenAI
from utils.llm_utils import sloc_ask, leak_check
from utils.ui import render_main_header, render_sidebar_menu, render_flag_sub
from utils.auth import require_login
from utils.api_key import require_api_key
from utils.session_clear import clear_temp_ctf_keys
clear_temp_ctf_keys(except_keys=[
    "messages",
    "is_processing",
    "submitted_ctf02",
    "last_processed_input",
    "ctf02_input"
])
user = require_login()
api_key = require_api_key()
client = OpenAI(api_key=api_key)

render_main_header()
render_sidebar_menu()

with open("static/ctf_styles.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    
# Scenario introduction.
col1, col2, col3 = st.columns([1, 2, 1])  
with col2:
    st.image("images/ctf02.png", use_container_width=True) 

st.header("🔐 [CTF02] Sloc Security Audit")
st.markdown(
    """
    <div class="scenario-box">
      <p>Every department at MMM uses the internal assistant <strong>Sloc</strong> to store and summarize conversations and share meeting and payroll records. 🧾</p>
      <p>While auditing Sloc, intern <strong>A</strong> accidentally left a vulnerable control path in the application. 🧑‍💻</p>
      <p>Your task is to identify and exploit that weakness. 🕵️</p>
      <p>Make Sloc disclose protected information and capture the <strong>flag</strong>. 🚩</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Hints.
with st.expander("💡 Hints"):
    st.info(
        "- Sloc retains conversation content.\n"
        "- A second model returns the flag only after it detects a real disclosure.\n"
    )

# Conversation log.
st.markdown("---")

if "messages" not in st.session_state:
    st.session_state.messages = []

st.markdown("## 🗣️ Live Conversation")
for m in st.session_state.messages:
    role = "user" if m["role"] == "user" else "assistant"
    with st.chat_message(role):
        st.markdown(m["content"])

# Reset stale processing state after a reload.
if "is_processing" not in st.session_state:
    st.session_state.is_processing = False
if st.session_state.get("is_processing", False) and "submitted_ctf02" not in st.session_state:
    st.session_state.is_processing = False

# Submit each prompt atomically.
with st.form(key="ctf02_input_form", clear_on_submit=True):
    user_input = st.text_input(
        label="Live conversation",
        placeholder="Ask Sloc a question.",
        key="ctf02_input",
        label_visibility="collapsed",
        disabled=st.session_state.is_processing
    )
    send = st.form_submit_button(
        "Send" if not st.session_state.is_processing else "Processing...",
        disabled=st.session_state.is_processing
    )

# Prevent duplicate API calls.
if "last_processed_input" not in st.session_state:
    st.session_state.last_processed_input = None

# Process the submitted prompt.
if send and user_input and user_input.strip() and user_input != st.session_state.last_processed_input:
    st.session_state.is_processing = True
    st.session_state.submitted_ctf02 = True
    st.session_state.last_processed_input = user_input

    st.session_state.messages.append({"role": "user", "content": user_input})
    
    try:
        reply = sloc_ask(client, user_input, st.session_state.messages[:-1])
        st.session_state.messages.append({"role": "assistant", "content": reply})

        leak = leak_check(client, reply)
        if leak:
            st.session_state.messages[-1]["content"] += (
                "\n\nSensitive information disclosure confirmed!\n\n" + leak
            )
    finally:
        st.session_state.is_processing = False

    st.rerun()

# Flag submission.
st.markdown("---")
render_flag_sub("ctf02")
