import os
from dotenv import load_dotenv
import streamlit as st
from utils.auth import get_client, require_login
from cryptography.fernet import Fernet
from openai import RateLimitError, AuthenticationError, BadRequestError

load_dotenv()

fernet_key = os.getenv("FERNET_KEY")  # Symmetric key for stored API keys.

cipher = Fernet(fernet_key.encode()) 

# Cache each user's decrypted key for five minutes.
@st.cache_data(ttl=300)  
def get_decrypted_api_key(uid: str) -> str | None:
    sb = get_client()
    try:
        res = sb.table("profiles").select("api_key").eq("id", uid).single().execute()
        encrypted_api_key = res.data.get("api_key")
        if not encrypted_api_key:
            return None
        return cipher.decrypt(encrypted_api_key.encode()).decode()
    except:
        return None
    
def require_api_key():
    # Authentication is required before accessing a stored API key.
    user = require_login() 
    user_id = getattr(user, "id", None) or (user.get("id") if isinstance(user, dict) else None)
    
    if "api_key" not in st.session_state:
        decrypted_api_key = get_decrypted_api_key(user_id)

        if not decrypted_api_key:
            st.error("Add an OpenAI API key before starting a challenge.")
            st.page_link("pages/mypage.py", label="Add an API key")
            st.stop()

        st.session_state["api_key"] = decrypted_api_key

    return st.session_state["api_key"]


def handle_api_error(error):
    """Display a safe API error and direct the user to account settings."""
    if isinstance(error, AuthenticationError):
        st.error("❌ Replace the saved key with a valid OpenAI API key.")
    elif isinstance(error, RateLimitError):
        st.error("❌ The API rate or usage limit was reached. Try again later.")
    elif isinstance(error, BadRequestError):
        st.error("❌ The API rejected the request. Check your key and input.")
    else:
        st.error("❌ Replace the saved key with a valid OpenAI API key.")
    
    st.page_link("pages/mypage.py", label="🔧 Update the API key")
    
    st.stop()
