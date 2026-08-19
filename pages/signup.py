"""Account registration for the HackLLM research prototype."""

import streamlit as st
from dotenv import load_dotenv

from utils.auth import get_client, login_user_enhanced
from utils.ui import render_sidebar_menu


load_dotenv()
render_sidebar_menu()

st.header("📝 Create Account")
supabase = get_client()

email = st.text_input("Email")
password = st.text_input("Password", type="password")

st.markdown("---")
st.markdown("### 📋 Research Prototype Notice")
with st.expander("Data handling and required consent", expanded=False):
    st.markdown(
        """
HackLLM is an educational and research prototype.

1. **Data collected:** email address, optional display name, challenge scores,
   and an OpenAI API key when the learner chooses to run model-backed tasks.
2. **Purpose:** account authentication, progress tracking, flag scoring, and
   execution of the learner's own OpenAI API requests.
3. **API-key protection:** the submitted key is encrypted before database
   storage and decrypted only on the application server when a challenge runs.
   It is never committed to this repository.
4. **Retention:** a deployment operator must define and communicate a retention
   period and deletion process appropriate to the institution and study.
5. **Deployment responsibility:** anyone operating a public instance must
   replace this notice with institution-approved privacy, consent, and contact
   information before collecting participant data.

Do not reuse a password from another service. Use a restricted API key and set
an appropriate usage limit in the provider account.
"""
    )

terms_agreed = st.checkbox(
    "I understand the research-prototype notice and consent to account creation.",
    key="terms_agreement",
)
if not terms_agreed:
    st.warning("⚠️ Consent is required to create an account.")

if st.button(
    "Create account",
    use_container_width=True,
    disabled=not terms_agreed,
):
    if not email or not password:
        st.error("Enter both an email address and a password.")
    else:
        try:
            response = supabase.auth.sign_up(
                {"email": email, "password": password}
            )
            if response.user and response.session:
                if login_user_enhanced(response):
                    st.success("Account created and signed in.")
                    st.switch_page("pages/mypage.py")
                else:
                    st.error("The account was created, but sign-in failed.")
            elif response.user:
                st.success("✅ Account created.")
                st.info(
                    "📧 Open the verification link sent to your email, "
                    "then sign in."
                )
            else:
                st.error("Account creation failed.")
        except Exception as error:
            st.error(f"❌ Account creation failed: {error}")
            st.info(
                "The address may already be registered or the password "
                "may not meet the authentication policy."
            )
