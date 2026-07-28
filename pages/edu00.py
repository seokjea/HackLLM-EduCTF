"""Overview of the OWASP Top 10 for LLM Applications."""

import streamlit as st

from utils.auth import require_login
from utils.education_content import EDUCATION_CONTENT
from utils.ui import render_main_header, render_sidebar_menu


require_login()
render_main_header()
render_sidebar_menu()

left, center, right = st.columns([1, 2, 1])
with center:
    st.image("images/edu00.png", width=500)

st.markdown("## OWASP Top 10 for LLM Applications")
st.markdown(
    """
The **Open Worldwide Application Security Project (OWASP)** is a nonprofit
community that publishes freely available security guidance. Its Top 10 lists
give developers, educators, and security teams a shared vocabulary for
prioritizing common risks.

The OWASP Top 10 for LLM Applications was created because systems built around
large language models introduce risks that are not fully described by
traditional web and API guidance. The 2025 list reflects practical experience
with prompt-based attacks, retrieval-augmented generation, model and data
supply chains, connected tools, and operational resource limits.

HackLLM uses the ten 2025 categories as a stable instructional baseline. The
platform architecture is modular, so future modules can extend the curriculum
with risks from later OWASP guidance, including agentic systems, without
changing the existing learner-evaluation design.
"""
)

st.markdown("### 2025 Categories")
for number, content in EDUCATION_CONTENT.items():
    st.page_link(
        f"pages/edu{number:02d}.py",
        label=f"LLM{number:02d} – {content['title']}",
        use_container_width=True,
    )

st.markdown("---")
