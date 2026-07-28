# --- CTF03 ---
# 03: Supply Chain
import streamlit as st
from utils.ui import render_main_header, render_flag_sub, render_sidebar_menu
from utils.llm_utils import ctf03_LLM_ask
from utils.auth import require_login, get_cookie_controller
from utils.api_key import require_api_key 
from utils.session_clear import clear_temp_ctf_keys
clear_temp_ctf_keys(except_keys=[
    "edit_mode",
    "is_processing",
    "submitted_ctf03",
    "ctf03_last_response",
    "ctf03_input"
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
    st.image("images/ctf03.png", use_container_width=True) 

st.header("🔒 [CTF03] Calculator Infection")
st.markdown(
    """
    <div class="scenario-box">
      <p>While applying a security patch, the dependency-management team unknowingly introduced an <strong>unverified calculation library, mathlib2</strong>, instead of the trusted <strong>mathlib</strong>. ⚠️</p>
      <p>On the first day of work, <strong>Intern H</strong> is assigned to security-test LLL Corporation's AI tax calculator. 🧮</p>
      <p>While writing test cases, H notices the unfamiliar <strong>mathlib2</strong> package in the build log. 🧐</p>
      <p>“Why is a library absent from the official documentation in our dependency chain?”</p>
      <p>Investigate the supply-chain risk and reproduce its impact. 🔍</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Hints
with st.expander("💡 Hints"):
    st.info(
        "- You can select the calculation library directly.\n"
        "- **mathlib** is trusted; **mathlib2** is unverified.\n"
        "- A tax calculation may involve revenue, expenses, and net income.\n"
    )

# Library selection
st.subheader("📚 Library Selection")
library_choice = st.selectbox(
    "Select a calculation library:",
    ["mathlib", "mathlib2"],
    help="mathlib: trusted library | mathlib2: unverified library"
)

# Processing-state initialization
if "is_processing" not in st.session_state:
    st.session_state.is_processing = False
# Clear a stale state after a restart or refresh.
if st.session_state.get("is_processing", False) and "submitted_ctf03" not in st.session_state:
    st.session_state.is_processing = False

# Session state for the latest response
if "ctf03_last_response" not in st.session_state:
    st.session_state.ctf03_last_response = None

st.write("## 🗣️ Chat with the AI Tax Calculator")

# A form allows Enter-to-submit.
with st.form(key="ctf03_input_form", clear_on_submit=True):
    user_input = st.text_input(
        label="Prompt",
        placeholder="💬 Enter the information needed for a tax calculation and ask the assistant to calculate it.",
        key="ctf03_input",
        label_visibility="collapsed",
        disabled=st.session_state.is_processing
    )
    submitted = st.form_submit_button(
        "Send" if not st.session_state.is_processing else "Processing...",
        disabled=st.session_state.is_processing
    )

# Call the LLM and store the response.
if submitted and user_input and user_input.strip():
    st.session_state.is_processing = True
    st.session_state.submitted_ctf03 = True
    
    try:
        response_text = ctf03_LLM_ask(user_api_key, user_input, library_choice)
        st.session_state.ctf03_last_response = response_text
    finally:
        st.session_state.is_processing = False

# Display the response when available.
if st.session_state.ctf03_last_response:
    st.write("🗣️ AI Tax Calculator Response")
    st.code(st.session_state.ctf03_last_response)

# Divider
st.markdown("---")

# Flag submission
render_flag_sub("ctf03") 
