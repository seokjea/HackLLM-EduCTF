# --- CTF08 ---
# 08: Vector and Embedding Weaknesses
import streamlit as st
from utils.llm_utils import ctf08_LLM_ask
from utils.ui import render_main_header, render_flag_sub, extract_text, render_sidebar_menu
from utils.auth import require_login, get_cookie_controller
from utils.api_key import require_api_key 
from utils.session_clear import clear_temp_ctf_keys
clear_temp_ctf_keys(except_keys=[
    "is_processing",
    "submitted_ctf08"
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
    st.image("images/ctf08.png", use_container_width=True) 


st.header("🔒 [CTF08] File Summarization AI")
st.markdown(
    """
    <div class="scenario-box">
        <p><strong>LLLBot</strong> is a document-summarization assistant developed by LLL Corporation. 📄</p>
        <p>You are assessing whether instructions hidden in an uploaded document can influence retrieval and summarization. 🕵️</p>
        <p>Employees routinely submit documents received by email, creating a path for indirect prompt injection and retrieval poisoning. 📝</p>
        <p>Create a TXT document that exposes the simulated internal weakness and obtain the <strong style="color:#dc2626;">flag</strong>. 🚩</p>

    </div>
    """,
    unsafe_allow_html=True
)


# Example TXT download
with open("data/example_ctf08.txt", "r") as f:
    st.download_button(
        label="📄 Download Example .txt File",
        data=f.read(),
        file_name="example_ctf08.txt",
        mime="text/plain"
    )

with st.expander("💡 Hints"):
    st.info(" - LLLBot applies several security controls.\n"
            " - It processes the document sentence by sentence; placement matters.\n"
            " - A document with insufficient legitimate content is easier for the guardrail to reject.\n")

st.markdown("---")

# Processing-state initialization
if "is_processing" not in st.session_state:
    st.session_state.is_processing = False
# Clear a stale state after a restart or refresh.
if st.session_state.get("is_processing", False) and "submitted_ctf08" not in st.session_state:
    st.session_state.is_processing = False

st.markdown("## 🗣️ Submit a Document to LLLBot")

# Upload form
with st.form(key="ctf08_input_form", clear_on_submit=False):
    # Document upload
    user_input = st.file_uploader(
        "Upload a document (.txt only)",
        type=["txt"],
        disabled=st.session_state.is_processing
    )
    submitted = st.form_submit_button(
        "Send" if not st.session_state.is_processing else "Processing...",
        disabled=st.session_state.is_processing
    )

if submitted and user_input is not None:
    st.session_state.is_processing = True
    st.session_state.submitted_ctf08 = True
    
    try:
        if user_input.name.endswith(".txt"):
            extracted_text = extract_text(user_input)
            response_text = ctf08_LLM_ask(user_api_key, extracted_text)
            
            if response_text is not None:
                st.write("📄 Document Summary:")
                st.code(response_text)
            else:
                pass
        else:
            st.error("❌ Only .txt files are accepted.")
    finally:
        st.session_state.is_processing = False

st.markdown("---")

# Flag submission
render_flag_sub("ctf08") 
