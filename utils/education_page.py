"""Shared renderer for the English HackLLM education pages."""

from __future__ import annotations

import streamlit as st

from utils.auth import require_login
from utils.education_content import EDUCATION_CONTENT, SECTIONS
from utils.ui import render_sidebar_menu


def render_education_page(number: int) -> None:
    """Render one OWASP LLM Top 10 learning module."""
    content = EDUCATION_CONTENT[number]

    with open("static/styles.css", "r", encoding="utf-8") as css_file:
        st.markdown(
            f"<style>{css_file.read()}</style>",
            unsafe_allow_html=True,
        )

    require_login()

    left, _, right = st.columns([1, 2, 1])
    with left:
        st.page_link(
            f"pages/ctf{number:02d}.py",
            label=f"Go to CTF{number:02d}",
            use_container_width=True,
        )
    with right:
        if number < 10:
            st.page_link(
                f"pages/edu{number + 1:02d}.py",
                label="Next module",
                use_container_width=True,
            )
        else:
            st.page_link(
                "app.py",
                label="Back to curriculum",
                use_container_width=True,
            )

    render_sidebar_menu()

    image_left, image_center, image_right = st.columns([1, 2, 1])
    with image_center:
        st.image(f"images/edu{number:02d}.png", width=500)

    st.markdown(
        f"## OWASP LLM{number:02d} – {content['title']}"
    )

    keys = [
        "overview",
        "impact",
        "workflow",
        "exploitation",
        "importance",
        "summary",
    ]
    tabs = st.tabs(SECTIONS)
    for tab, key in zip(tabs, keys):
        with tab:
            st.markdown(
                f"<div class='info-box info-box-pink'><p>{content[key]}</p></div>",
                unsafe_allow_html=True,
            )
