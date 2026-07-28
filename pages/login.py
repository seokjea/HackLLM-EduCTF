import streamlit as st
import time

st.set_page_config(page_title="Sign In", page_icon="🔐")

from utils.ui import render_sidebar_menu
from utils.auth import get_client, get_cookie_controller, login_user_enhanced

cookie = get_cookie_controller()

render_sidebar_menu()

st.header("🔐 Sign In")

supabase = get_client()

if st.session_state.get("user"):
    st.switch_page("pages/mypage.py")

email = st.text_input("Email")
pwd   = st.text_input("Password", type="password")

if st.button("Sign in", use_container_width=True):
    try:
        res = supabase.auth.sign_in_with_password({ "email": email, "password": pwd })

        if res.user:
            # Restore the signed persistent session.
            if login_user_enhanced(res.user.id):
                st.success("Signed in successfully! 🎉")
                
                # Cache the encrypted profile value for the existing flow.
                api_key_res = supabase.table("profiles").select("api_key").eq("id", res.user.id).maybe_single().execute()
                api_key = api_key_res.data.get("api_key") if api_key_res.data else None
                
                if api_key:
                    st.session_state["api_key"] = api_key
                if not st.session_state.get("edit_mode"):
                    st.session_state["edit_mode"] = False

                time.sleep(1)
                st.rerun()
            else:
                st.error("The session could not be initialized.")
        else:
            st.error("Sign-in failed.")
        st.switch_page("pages/mypage.py")
    except Exception as e:
        st.error(f"❌ Sign-in failed: {e}")
