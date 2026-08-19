import time

import streamlit as st


st.set_page_config(page_title="Sign In", page_icon="🔐")

from utils.ui import render_sidebar_menu
from utils.auth import get_client, login_user_enhanced


render_sidebar_menu()

st.header("🔐 Sign In")

supabase = get_client()

if st.session_state.get("user"):
    st.switch_page("pages/mypage.py")

email = st.text_input("Email")
pwd = st.text_input("Password", type="password")

if st.button("Sign in", use_container_width=True):
    try:
        res = supabase.auth.sign_in_with_password(
            {"email": email, "password": pwd}
        )

        if res.user and res.session:
            # Bind the returned token pair to this Streamlit session and to
            # PostgREST so Supabase RLS can resolve auth.uid().
            if login_user_enhanced(res):
                st.success("Signed in successfully! 🎉")
                if not st.session_state.get("edit_mode"):
                    st.session_state["edit_mode"] = False
                time.sleep(1)
                st.switch_page("pages/mypage.py")
            else:
                st.error("The session could not be initialized.")
        elif res.user:
            st.error("Confirm the email address before signing in.")
        else:
            st.error("Sign-in failed.")
    except Exception as error:
        st.error(f"❌ Sign-in failed: {error}")
