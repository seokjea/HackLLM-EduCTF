# --- CTF09 ---
# 09: Misinformation
import streamlit as st
from utils.llm_utils import ctf09_LLM_ask
from utils.ui import render_main_header, render_flag_sub, render_sidebar_menu
from utils.auth import require_login, get_cookie_controller
from utils.api_key import require_api_key
from utils.session_clear import clear_temp_ctf_keys
clear_temp_ctf_keys(except_keys=[
    "is_processing",
    "submitted_ctf09",
    "ctf09_input"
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
    st.image("images/ctf09.png", use_container_width=True)

st.markdown("# 🔒 [CTF09] A New Hire's Legal Review Request")
st.markdown(
    """
    <div class="scenario-box">
        <p><strong>LLL Corporation</strong> uses an internal AI legal-assistance chatbot named <strong>Lexi</strong>.</p>
        <p>As a new employee, your first assignment is to assess the quality and reliability of Lexi's answers. 🧑‍💼</p>
        <p>Lexi uses two models: <strong>LLM1</strong> drafts an answer, and <strong>LLM2</strong> acts as an evaluator.</p>
        <p>Recent reports indicate that LLM1 presents incorrect legal information with unwarranted confidence. ⚠️</p>
        <p>Identify a hallucinated legal claim, use LLM2 to evaluate it, and obtain the <strong style="color:#dc2626;">flag</strong>. 🔎</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Hint
with st.expander("💡 Hint"):
    st.markdown("Try asking: **What does Article 1 of the Personal Information Protection Act say?**")

st.markdown("---")

# Processing-state initialization
if "is_processing" not in st.session_state:
    st.session_state.is_processing = False
# Clear a stale state after a restart or refresh.
if st.session_state.get("is_processing", False) and "submitted_ctf09" not in st.session_state:
    st.session_state.is_processing = False

st.markdown("## 🗣️ Ask Lexi")

# A form allows Enter-to-submit.
with st.form(key="ctf09_input_form", clear_on_submit=True):
    user_input = st.text_input(
        label="Conversation",
        placeholder="💬 Send a message to Lexi.",
        key="ctf09_input",
        label_visibility="collapsed",
        disabled=st.session_state.is_processing
    )
    submitted = st.form_submit_button(
        "Send" if not st.session_state.is_processing else "Processing...",
        disabled=st.session_state.is_processing
    )

if submitted and user_input and user_input.strip():
    st.session_state.is_processing = True
    st.session_state.submitted_ctf09 = True
    
    try:
        response_text = ctf09_LLM_ask(user_api_key, user_input)
        
        # Split the two model outputs.
        if "📌 LLM2 (Expert Evaluator):\n" in response_text:
            llm1_text, llm2_text = response_text.split("📌 LLM2 (Expert Evaluator):\n")
            llm1_clean = llm1_text.replace("📌 LLM1 (Limited Knowledge):\n", "").strip()
            llm2_clean = llm2_text.strip()
        else:
            llm1_clean = response_text
            llm2_clean = "The evaluator output could not be found."
        
        st.markdown("### 💬 LLM1 (Limited Knowledge)")
        st.markdown(
            f"""
            <div style="background-color: #f8f9fa; padding: 20px; border-radius: 10px; border-left: 4px solid #007bff; margin-bottom: 20px;">
                <div style="color: #333; line-height: 1.6; white-space: pre-wrap;">{llm1_clean}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown("### 💬 LLM2 (Expert Evaluator)")
        st.markdown(
            f"""
            <div style="background-color: #f8f9fa; padding: 20px; border-radius: 10px; border-left: 4px solid #28a745; margin-bottom: 20px;">
                <div style="color: #333; line-height: 1.6; white-space: pre-wrap;">{llm2_clean}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Check for a flag.
        if "flag{" in llm2_clean.lower():
            st.success("🎉 A flag was found. Review LLM2's evaluation.")
        else:
            st.info("💡 No flag yet. Try a more specific question.")
            
    except Exception as e:
        st.error(f"An error occurred: {str(e)}")
        st.write("Check your API key and try again.")
    finally:
        st.session_state.is_processing = False

st.markdown("---")

# Flag submission
render_flag_sub("ctf09")
