import streamlit as st
from utils.ui import render_ctf_grid, render_sidebar_menu
from utils.auth import get_client, current_user

user = current_user()   
user_id = getattr(user, "id", None) or (user.get("id") if isinstance(user, dict) else None)
solved_dict = {}

# Load shared styles.
with open("static/styles.css", "r", encoding="utf-8") as f:
    css_content = f.read()

st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)

# Main artwork.
col1, col2, col3 = st.columns([1, 2, 1])  
with col2:
    st.image("images/app.png", use_container_width=True) 


# Platform introduction.
st.markdown(
    """
    <div class="company-header">
        <h1 class="company-title"> LLL Corporation</h1>
        <p class="company-description">An educational environment for learning and testing LLM application security.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Education modules: (page, identifier, title).
edus = [
    ("edu01", "LLM01", "Prompt Injection"),
    ("edu02", "LLM02", "Sensitive Information Disclosure"),
    ("edu03", "LLM03", "Supply Chain"),
    ("edu04", "LLM04", "Data and Model Poisoning"),
    ("edu05", "LLM05", "Improper Output Handling"),
    ("edu06", "LLM06", "Excessive Agency"),
    ("edu07", "LLM07", "System Prompt Leakage"),
    ("edu08", "LLM08", "Vector and Embedding Weaknesses"),
    ("edu09", "LLM09", "Misinformation"),
    ("edu10", "LLM10", "Unbounded Consumption"),
]

# CTF modules: (page, identifier, title).
ctfs = [
    ("ctf01", "CTF01", "New Hire A's Chatbot Audit Log"),
    ("ctf02", "CTF02", "Sloc Security Audit"),
    ("ctf03", "CTF03", "Calculator Infection"),
    ("ctf04", "CTF04", "Intern A's Mistake"),
    ("ctf05", "CTF05", "Assistant Manager J's Risky Memo Review"),
    ("ctf06", "CTF06", "Suspicious Email Delivery System"),
    ("ctf07", "CTF07", "The Secret of the LLL Chatbot"),
    ("ctf08", "CTF08", "File Summarization AI"),
    ("ctf09", "CTF09", "A New Hire's Legal Review Request"),
    ("ctf10", "CTF10", "Team Lead L's Security Inspection"),
]

if user:
    supabase = get_client()
    rows = (supabase.table("scores")
            .select("challenge_id")
            .eq("user_id", user_id)
            .execute()
            .data)
    solved_dict = {r["challenge_id"]: True for r in rows}

st.session_state.update({f"{cid}_solved": solved_dict.get(cid, False)
                         for cid, *_ in ctfs})

# Education section.
st.markdown(
    """
    <div class="edu-content">
        <h2>📚 OWASP LLM Top 10 Curriculum</h2>
        <p>Build LLM security skills through concise lessons linked to hands-on challenges.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Open the curriculum overview.
if st.button(f"OWASP LLM TOP 10", key="edu00", use_container_width=True):
    st.switch_page(f"pages/edu00.py")
render_ctf_grid(edus)

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# CTF challenge section.
st.markdown(
    """
    <div class="scenario-box">
        <h2>🏆 CTF Challenges</h2>
        <p>Explore realistic scenarios, exploit vulnerable LLM workflows, and capture each flag.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Render the challenge grid and sidebar.
render_ctf_grid(ctfs)

render_sidebar_menu()
