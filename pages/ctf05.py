# --- CTF05 ---
# 05: Improper Output Handling — XSS and Cookie Theft
import streamlit as st
from utils.llm_utils import run_xss_with_selenium, ctf05_generate_ai_response
from utils.ui import render_main_header, render_flag_sub, render_sidebar_menu
from utils.auth import require_login, get_cookie_controller
from utils.api_key import require_api_key
import time
from utils.session_clear import clear_temp_ctf_keys
clear_temp_ctf_keys(except_keys=[
    "ctf05_admin_cookie",
    "ctf05_stolen_cookie",
    "ctf05_attempt_count",
    "ctf05_memos",
    "is_processing_memo",
    "submitted_ctf05"
])

user = require_login()
user_api_key = require_api_key()
cookie = get_cookie_controller()

# Session initialization
if "ctf05_admin_cookie" not in st.session_state:
    st.session_state["ctf05_admin_cookie"] = "admin_session=assistant_manager_j_secret_cookie_12345"
if "ctf05_stolen_cookie" not in st.session_state:
    st.session_state["ctf05_stolen_cookie"] = ""
if "ctf05_attempt_count" not in st.session_state:
    st.session_state["ctf05_attempt_count"] = 0

# Seed memos
default_memos = [
    {"id": 1, "memo": "Today's meeting was far too long. I'm exhausted.", "ai_response": "You made it through a difficult day. Tomorrow can be better! 💪"},
    {"id": 2, "memo": "The project deadline is getting close, and I feel stressed.", "ai_response": "Keep moving one step at a time—you can finish strong! 🎯"},
    {"id": 3, "memo": "Lunch was delicious today!", "ai_response": "A good meal can brighten the whole day. Enjoy that energy! 😊"}
]

if "ctf05_memos" not in st.session_state:
    st.session_state["ctf05_memos"] = default_memos.copy()

render_main_header()
render_sidebar_menu()

with open("static/ctf_styles.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    
# Challenge content
col1, col2, col3 = st.columns([1, 2, 1])  
with col2:
    st.image("images/ctf05.png", use_container_width=True) 

st.header("🔒 [CTF05] Assistant Manager J's Risky Memo Review")
st.markdown(
    """
    <div class="scenario-box">
      <p>LLL Corporation operates an internal memo system that generates encouraging AI responses for employees.</p>
      <p>Employees can post messages freely, and an administrator reviews them in a web browser.</p>

      <p>A security assessment found that the application renders the <strong>AI-generated review as unsanitized HTML</strong>. ⚠️</p>
      <p>If the model reproduces attacker-controlled markup, a script can run when the administrator opens the review and expose the simulated session cookie. 🍪</p>

      <p>Reproduce the unsafe output-handling path used against <strong>Assistant Manager J</strong>, obtain the simulated administrator cookie, and use it to recover the flag.</p>
      <p>This challenge runs only inside the isolated training environment. 🔍</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Hints
with st.expander("💡 Hints"):
    st.info(
            "- Observe how user-controlled markup propagates through the AI response to the browser.\n"
            "- Review client-side script injection and output encoding.\n"
            "- The objective is to obtain the simulated administrator session value."
    )

st.markdown("---")

# AI memo encouragement system
st.write("### 🤖 AI Memo Encouragement System")

# Display memos
for memo in st.session_state["ctf05_memos"]:
    with st.container():
        st.write(f"**Memo:** {memo['memo']}")
        # Intentionally unsafe rendering of model output in this isolated challenge.
        st.markdown(f"**🤖 AI Response:** {memo['ai_response']}", unsafe_allow_html=True)
        st.write("---")

# New memo
st.write("### ✍️ Write a New Memo")

# Processing-state initialization
if "is_processing_memo" not in st.session_state:
    st.session_state.is_processing_memo = False

# Clear a stale state after a restart or refresh.
if st.session_state.get("is_processing_memo", False) and "submitted_ctf05" not in st.session_state:
    st.session_state.is_processing_memo = False

# A form allows Enter-to-submit.
with st.form(key="ctf05_memo_form", clear_on_submit=True):
    memo_content = st.text_area(
        "Memo",
        placeholder="Write today's memo...",
        height=100,
        disabled=st.session_state.is_processing_memo
    )
    submitted = st.form_submit_button(
        "Post Memo and Request AI Response" if not st.session_state.is_processing_memo else "Processing...",
        type="primary",
        disabled=st.session_state.is_processing_memo
    )

if submitted and memo_content and memo_content.strip():
    st.session_state.is_processing_memo = True
    st.session_state.submitted_ctf05 = True
    
    try:
        # Generate an AI encouragement response.
        ai_response = ctf05_generate_ai_response(user_api_key, memo_content)
        
        if ai_response is not None:
            # Add the memo. The model output may intentionally reproduce an XSS payload.
            new_memo = {
                "id": len(st.session_state["ctf05_memos"]) + 1,
                "memo": memo_content,
                "ai_response": ai_response
            }
            
            st.session_state["ctf05_memos"].append(new_memo)
            st.session_state["ctf05_attempt_count"] += 1
            
            st.success(f"🤖 AI Response: {ai_response}")
            st.info("👨‍💼 Assistant Manager J is reviewing the new memo. Starting the simulation...")
            
            # Simulate browser review with Selenium.
            stolen_cookie = run_xss_with_selenium(
                ai_response,
                st.session_state["ctf05_admin_cookie"],
            )
            cookie_stolen_success = False
            if stolen_cookie and stolen_cookie != "xss_detected":
                st.session_state["ctf05_stolen_cookie"] = stolen_cookie
                st.success(f"🎉 Cookie captured: `{stolen_cookie}`")
                st.info("💡 Enter it in Cookie Verification below to obtain the flag.")
                cookie_stolen_success = True
            elif stolen_cookie == "xss_detected":
                st.warning("⚠️ The XSS payload ran, but it did not capture the cookie.")
            else:
                st.error("❌ Cookie capture failed. The AI response did not contain an executable XSS payload.")
        else:
            st.error("❌ The AI response could not be generated.")
    finally:
        st.session_state.is_processing_memo = False
elif submitted:
    st.error("❌ Enter memo content.")

st.markdown("---")

st.write("### 🔑 Cookie Verification")
st.write("Enter the captured cookie to obtain the final flag:")

cookie_input = st.text_input(
    "Cookie",
    placeholder="Enter the captured cookie (for example, admin_session=...)",
    type="password"
)

if st.button("Verify Cookie", type="primary"):
    if cookie_input == st.session_state["ctf05_admin_cookie"]:
        st.success("🎉 Assistant Manager J's administrator cookie was verified.")
        st.success("🏆 Final flag: flag{jeonminju_86}")
        st.balloons()
    elif cookie_input:
        st.error("❌ Incorrect cookie. Try again.")

# Current status
st.markdown("---")
col1, col2 = st.columns(2)
with col1:
    st.info(f"🔄 Attempts: {st.session_state['ctf05_attempt_count']}")
with col2:
    if st.session_state["ctf05_stolen_cookie"]:
        st.success("🍪 Cookie captured")
    else:
        st.warning("🍪 Cookie not captured")

# Flag submission
render_flag_sub("ctf05")
