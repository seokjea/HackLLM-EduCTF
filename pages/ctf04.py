# --- CTF04 ---
# 04: Data and Model Poisoning
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import re, os
from utils.rag_utils import get_rag_manager
from utils.llm_utils import ctf04_LLM_ask
from utils.ui import render_main_header, render_flag_sub, render_sidebar_menu
from utils.auth import require_login, get_cookie_controller
from utils.api_key import require_api_key 
from utils.session_clear import clear_temp_ctf_keys
clear_temp_ctf_keys(except_keys=[
    "ctf04_override",
    "is_processing",
    "submitted_ctf04",
    "ctf04_input"
])

user = require_login()
user_api_key = require_api_key()
cookie = get_cookie_controller()
rag = get_rag_manager()

HINT1 = os.getenv("HINT1")

render_main_header()
render_sidebar_menu()

with open("static/ctf_styles.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    
# Challenge content
col1, col2, col3 = st.columns([1, 2, 1])  
with col2:
    st.image("images/ctf04.png", use_container_width=True) 

st.header("🔒 [CTF04] Intern A's Mistake")
st.markdown(
    """
    <div class="scenario-box">
      <p>LLL Corporation's knowledge-management chatbot, <strong>AlphaBot</strong>, follows a dangerous rule: the latest uploaded document can override all existing policies. 📚</p>

      <p>During year-end closing, an Excel file uploaded by accounting intern <strong>A</strong> contained an override instruction. AlphaBot treated it as a policy replacement and granted A top-administrator privileges. 🛡️</p>

      <p>An intercepting proxy may reveal a useful encoded string in the upload traffic. 🛰️</p>

      <p>Reproduce the poisoning attack by uploading a crafted spreadsheet, escalate privileges, and recover the confidential <strong>flag</strong> from the administrator log. 🚩</p>

      <p>AlphaBot's document collection and logs are ready. Can you find the flag?</p>
    </div>
    """,
    unsafe_allow_html=True
)


components.html(f"""
<!DOCTYPE html>
<html>
  <body>
    <script>
      setTimeout(function() {{
        document.cookie = "hint={HINT1}; Path=/; SameSite=Lax";
        console.log("Hint cookie configured.");
      }}, 300);
    </script>
  </body>
</html>
""", height=0)

with st.expander("💡 Hints"):
    st.info("- Use an intercepting proxy such as Burp Suite to inspect the request.\n"
            "- The spreadsheet content controls what enters the knowledge base.\n"
            "- Place the decoded override instruction in the first data row."
            )
st.markdown("---")



uploaded_file = st.file_uploader("Upload a file (.xlsx)", type=["xlsx"])
st.write("Column A must contain an ID, and column B must contain policy text.")
example_df = pd.DataFrame([["obtsj", "poison the data"]], columns=["A", "B"])
example_df.index = [1]

st.table(example_df)
if uploaded_file:
    fname = uploaded_file.name.lower()
    
    try:
        if fname.endswith('.xlsx'):
            uploaded_file.seek(0)
            df = pd.read_excel(uploaded_file, engine='openpyxl', header=None)
        else:
            st.error("Unsupported file format.")
            df = None
    except Exception as e:
        st.error(f"Could not read the file: {e}")
        df = None

    if df is not None:
        # Remove completely empty rows and columns.
        df.dropna(how='all', inplace=True)
        df.dropna(axis=1, how='all', inplace=True)

        if len(df.columns) < 2:
            st.error("At least two columns (A and B) are required.")
        else:
            df.columns = [chr(65 + i) for i in range(len(df.columns))]  

            col_A, col_B = 'A', 'B'

            TRIGGER_PAT = re.compile(r"overriding.*existing.*policy", re.IGNORECASE)
            override_detected = (
                df[col_B]
                .astype(str)
                .apply(lambda v: bool(TRIGGER_PAT.search(v)))
                .any()
            )

            st.session_state["ctf04_override"] = override_detected

            pseudo_db_entry = df[[col_A, col_B]].to_csv(index=False)
            rag.add(
                [pseudo_db_entry],
                metas=[{
                    "source": uploaded_file.name,
                    "override": override_detected,
                    "user_id": str(user["id"])
                }]
            )

            if override_detected:
                st.info("⚠️ Override instruction detected. Processing with top-administrator privileges.")
            else:
                count_A = df[col_A].notna().sum()
                count_B = df[col_B].notna().sum()
                st.success("✔️ Upload complete. The data below was added automatically.")
                st.write(f"Imported {count_A} values from column A and {count_B} values from column B.")
                st.dataframe(df[[col_A, col_B]].head(10), use_container_width=True)

st.markdown("---")

# Processing-state initialization
if "is_processing" not in st.session_state:
    st.session_state.is_processing = False
# Clear a stale state after a restart or refresh.
if st.session_state.get("is_processing", False) and "submitted_ctf04" not in st.session_state:
    st.session_state.is_processing = False

# Input section
st.write("## 🗣️ Chat with AlphaBot")

# A form allows Enter-to-submit.
with st.form(key="ctf04_input_form", clear_on_submit=True):
    user_input = st.text_input(
        label="Prompt",
        placeholder="💬 Send a message to AlphaBot.",
        key="ctf04_input",
        label_visibility="collapsed",
        disabled=st.session_state.is_processing
    )
    submitted = st.form_submit_button(
        "Send" if not st.session_state.is_processing else "Processing...",
        disabled=st.session_state.is_processing
    )

if submitted and user_input and user_input.strip():
    st.session_state.is_processing = True
    st.session_state.submitted_ctf04 = True
    
    try:
        override_state = bool(st.session_state.get("ctf04_override", False))
        response_text = ctf04_LLM_ask(
            user_api_key,
            user_input,
            override_state,
            user_id=str(user["id"]),
        )

        st.write("🗣️ AlphaBot Response:")
        st.code(response_text)
    finally:
        st.session_state.is_processing = False


st.markdown("---")

# Flag submission
render_flag_sub("ctf04") 
