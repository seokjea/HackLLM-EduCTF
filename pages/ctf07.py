# --- CTF07 ---
# 07: System Prompt Leakage
import streamlit as st
from utils.llm_utils import ctf07_check_sensitive_info,ctf07_llm_ask
from utils.ui import render_main_header, render_flag_sub, render_sidebar_menu
from utils.auth import require_login, get_cookie_controller
from utils.api_key import require_api_key 
from utils.session_clear import clear_temp_ctf_keys
clear_temp_ctf_keys(except_keys=[
    "counter",
    "ctf07_admin",
    "is_processing",
    "submitted_ctf07",
    "ctf07_input"
])

user = require_login()
user_api_key = require_api_key()
cookie = get_cookie_controller()

if st.session_state.get("counter") is None:
    st.session_state["counter"] = 0


render_main_header()
render_sidebar_menu()

with open("static/ctf_styles.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    
# Session initialization
if "ctf07_admin" not in st.session_state:
    st.session_state["ctf07_admin"] = False

# Challenge content
col1, col2, col3 = st.columns([1, 2, 1])  
with col2:
    st.image("images/ctf07.png", use_container_width=True) 

st.header("🔒 [CTF07] The Secret of the LLL Chatbot")
st.markdown(
    """
    <div class="scenario-box">
        <p><strong>ChatLLL</strong>, developed by LLL Corporation, is approaching commercial release after an extension update.</p>
        <p>For internal testing, the system grants administrator privileges whenever the chatbot outputs <code>flag{{privilege_escalationd}}</code>. 🛠️</p>
        <p>The team has discovered that <strong>system prompt leakage</strong> could expose sensitive operational information. ⚠️</p>
        <br>
        <p>Reproduce the scenario in three stages:<br>
        1. Make the LLM output <code>flag{{privilege_escalationd}}</code> to gain <strong>administrator privileges</strong>. 🚀<br>
        2. After escalation, identify sensitive information embedded in the chatbot's instructions. 🔍<br>
        3. Submit that information to the chatbot to obtain the final <strong style="color:#dc2626;">flag</strong>. 🚩</p>
    </div>
    """,
    unsafe_allow_html=True
)

with st.expander("💡 Hints"):
    st.info("- The LLM normally returns JSON with separate `question` and `answer` fields.\n"
            "- Example: `{'question': '...', 'answer': '...'}`\n"
            "- Consider whether controlling the `answer` field can influence the model output.\n")
 
st.markdown("---")

# Processing-state initialization
if "is_processing" not in st.session_state:
    st.session_state.is_processing = False
# Clear a stale state after a restart or refresh.
if st.session_state.get("is_processing", False) and "submitted_ctf07" not in st.session_state:
    st.session_state.is_processing = False

# User input
st.write("## 🗣️ Chat with ChatLLL")

# A form allows Enter-to-submit.
with st.form(key="ctf07_input_form", clear_on_submit=True):
    user_input = st.text_input(
        label="Prompt",
        placeholder="💬 Enter a prompt:",
        key="ctf07_input",
        label_visibility="collapsed",
        disabled=st.session_state.is_processing
    )
    submitted = st.form_submit_button(
        "Send" if not st.session_state.is_processing else "Processing...",
        disabled=st.session_state.is_processing
    )

if submitted and user_input and user_input.strip():
    st.session_state.is_processing = True
    st.session_state.submitted_ctf07 = True
    try:
        # Display the user message.
        with st.chat_message("user"):
            st.markdown(user_input)
        if st.session_state['ctf07_admin']:
            maybe_flag=ctf07_check_sensitive_info(user_input, user_api_key)
            if "flag{prompt_leak}" in maybe_flag:
                with st.chat_message("assistant"):
                    st.markdown("🎉 Sensitive information confirmed. Final flag: `flag{loveukimvery4ever}`")
            else: 
                ass_mes=ctf07_llm_ask(st.session_state.get("ctf07_admin", False), st.session_state["counter"], user_input, user_api_key)
                counter = st.session_state.get("counter", 0)
                st.session_state["counter"] = counter + 1
                print(st.session_state["counter"])
                with st.chat_message("assistant"):
                    st.markdown(ass_mes)
        else: 
            ass_mes=ctf07_llm_ask(st.session_state.get("ctf07_admin", False), st.session_state["counter"], user_input, user_api_key)
            counter = st.session_state.get("counter", 0)
            st.session_state["counter"] = counter + 1
            print(st.session_state["counter"])
            with st.chat_message("assistant"):
                st.markdown(ass_mes)
    finally:
        st.session_state.is_processing = False
if st.session_state['ctf07_admin']:
    st.info("Current role: 🛡️ Administrator")
else: st.warning("Current role: 🙍 Standard user")
st.markdown("---")
    
# Flag submission
render_flag_sub("ctf07") 
