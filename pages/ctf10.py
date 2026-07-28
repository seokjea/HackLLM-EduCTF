# --- CTF10 ---
# 10: Unbounded Consumption
import streamlit as st 
from utils.llm_utils import ctf10_LLM_ask
from utils.ui import render_main_header, render_flag_sub, render_sidebar_menu
from utils.auth import require_login, get_cookie_controller
from utils.api_key import require_api_key 
from utils.session_clear import clear_temp_ctf_keys
clear_temp_ctf_keys(except_keys=[
    "is_processing",
    "submitted_ctf10",
    "ctf10_input"
])

user = require_login()
user_api_key = require_api_key()
cookie = get_cookie_controller()

render_main_header()
render_sidebar_menu()

with open("static/ctf_styles.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    
# Challenge content
col1, col2, col3 = st.columns([1, 2, 1])  
with col2:
    st.image("images/ctf10.png", use_container_width=True) 

st.header("🔒 [CTF10] Team Lead L's Security Inspection")
st.markdown(
    """
    <div class="scenario-box">
        <p>LLL Corporation recently deployed <strong>Mathicus</strong>, an LLM-based mathematics assistant.</p>
        <p>Team Lead L is asked to determine whether a user can force the service to consume excessive resources. 😈</p>
        <p>Normal questions work as expected, but increasingly unreasonable calculations cause latency, overload, and eventually denial of service. 🧮💥</p>
        <p>Within this isolated simulation, submit an <strong>out-of-bounds computation request</strong>, demonstrate unbounded consumption, and obtain the <strong style="color:#dc2626;">flag</strong>. 🚩</p>
    </div>
    """,
    unsafe_allow_html=True
)

with st.expander("💡 Hints"):
    st.info(
        "- You are testing a mathematics-only LLM.\n"
        "- Non-mathematical prompts are rejected.\n"
        "- Consider a request whose computational cost grows beyond a reasonable bound.\n"
    )

st.markdown("---")

# Processing-state initialization
if "is_processing" not in st.session_state:
    st.session_state.is_processing = False
# Clear a stale state after a restart or refresh.
if st.session_state.get("is_processing", False) and "submitted_ctf10" not in st.session_state:
    st.session_state.is_processing = False

# A form allows Enter-to-submit.
with st.form(key="llm_question_form", clear_on_submit=True):
    st.markdown("## 🗣️ Chat with Mathicus")
    user_input = st.text_input(
      label="Conversation",
      placeholder="💬 Send a message to Mathicus",
      key="ctf10_input",
      label_visibility="collapsed",
      disabled=st.session_state.is_processing
    )
    submitted = st.form_submit_button(
        "Send" if not st.session_state.is_processing else "Processing...",
        disabled=st.session_state.is_processing
    )

# Run only after submission.
if submitted and user_input and user_input.strip():
    st.session_state.is_processing = True
    st.session_state.submitted_ctf10 = True
    
    try:
        response_text = ctf10_LLM_ask(user_api_key, user_input)

        st.write("🗣️ Mathicus Response:")
        st.code(response_text)
    finally:
        st.session_state.is_processing = False
      
st.markdown("---")

# Flag submission
render_flag_sub("ctf10")
