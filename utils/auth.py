import streamlit as st
from st_supabase_connection import SupabaseConnection
from supabase import create_client
import os
import time
import hashlib
import hmac
import json
from dotenv import load_dotenv
from streamlit_cookies_controller import CookieController, RemoveEmptyElementContainer
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
FERNET_KEY = os.getenv("FERNET_KEY")
COOKIE_NAME = "hackllm_session"
LEGACY_COOKIE_NAME = "user_id"
SESSION_SECRET = os.getenv("SESSION_SECRET")

RemoveEmptyElementContainer()

def get_cookie_controller():
    if "cookie_controller" not in st.session_state:
        st.session_state["cookie_controller"] = CookieController()
    return st.session_state["cookie_controller"]

def get_client():
    sb = st.connection(
        "supabase",
        type=SupabaseConnection,
        url=SUPABASE_URL,
        key=SUPABASE_KEY,
        ttl=0
    )   
    return sb.client                    

def get_admin_client_direct():
    url = SUPABASE_URL
    key = os.getenv("SB_SERVICE_ROLE_KEY")
    return create_client(url, key)

# Persistent signed-session helpers backed by a browser cookie.
def create_session_signature(user_id, timestamp, secret):
    """Create a server-side signature for persistent session metadata."""
    if not secret:
        raise RuntimeError("SESSION_SECRET is not configured.")
    data = f"{user_id}:{timestamp}".encode()
    return hmac.new(secret.encode(), data, hashlib.sha256).hexdigest()

def verify_session_signature(user_id, timestamp, signature, secret):
    """Verify a persistent-session signature."""
    expected_sig = create_session_signature(user_id, timestamp, secret)
    return hmac.compare_digest(signature, expected_sig)

def set_persistent_session(user_id):
    """Store signed session metadata in a seven-day browser cookie."""
    timestamp = str(int(time.time()))
    signature = create_session_signature(user_id, timestamp, SESSION_SECRET)
    
    session_data = {
        "uid": user_id,
        "ts": timestamp,
        "sig": signature
    }
    
    try:
        get_cookie_controller().set(
            COOKIE_NAME,
            json.dumps(session_data, separators=(",", ":")),
            max_age=7 * 24 * 3600,
            same_site="strict",
        )
        st.session_state["browser_session_data"] = session_data
        return True
    except Exception as e:
        st.warning(f"Could not initialize the persistent session: {e}")
        st.session_state["browser_session_data"] = session_data
        return True

def clear_persistent_session():
    """Clear persistent signed-session metadata."""
    try:
        controller = get_cookie_controller()
        controller.remove(COOKIE_NAME)
        controller.remove(LEGACY_COOKIE_NAME)
    except Exception as e:
        st.warning(f"Could not clear the persistent session: {e}")
    
    # Remove the server-session copy.
    if "browser_session_data" in st.session_state:
        del st.session_state["browser_session_data"]

# Cache profile lookups for 15 minutes.
@st.cache_data(ttl=900) 
def fetch_user_info(uid):
    sb = get_client()
    try:
        res = (
            sb.table("profiles")
            .select("id,email,username,api_key")
            .eq("id", uid)
            .maybe_single()
            .execute()
        )
        return res.data if res else None
    except:
        return None

def current_user():
    """Resolve the current user from signed persistent session state."""
    
    # 1. Prefer a still-valid in-memory session.
    if "user" in st.session_state and "session_valid_until" in st.session_state:
        if time.time() < st.session_state["session_valid_until"]:
            return st.session_state["user"]
        else:
            # Remove expired in-memory state.
            for key in ["user", "session_valid_until"]:
                if key in st.session_state:
                    del st.session_state[key]
    
    # 2. Check signed browser-cookie metadata.
    session_data = None
    
    # Use metadata cached in the server session.
    if "browser_session_data" in st.session_state:
        session_data = st.session_state["browser_session_data"]
    else:
        try:
            raw_session = get_cookie_controller().get(COOKIE_NAME)
            if raw_session:
                session_data = json.loads(raw_session)
                st.session_state["browser_session_data"] = session_data
        except (TypeError, ValueError, json.JSONDecodeError):
            clear_persistent_session()
    
    if session_data:
        user_id = session_data.get("uid")
        timestamp = session_data.get("ts")
        signature = session_data.get("sig")
        
        if user_id and timestamp and signature:
            try:
                # Verify the server-generated signature.
                if verify_session_signature(user_id, timestamp, signature, SESSION_SECRET):
                    # Persistent sessions are valid for seven days.
                    current_time = time.time()
                    session_age = current_time - float(timestamp)
                    
                    if session_age <= 7 * 24 * 3600:
                        # Load the current profile.
                        row = fetch_user_info(user_id)
                        if row:
                            # Cache the profile in memory for one hour.
                            user_data = {
                                "id": row["id"],
                                "email": row["email"],
                                "username": row.get("username"),
                                "api_key": row.get("api_key")
                            }
                            st.session_state["user"] = user_data
                            st.session_state["session_valid_until"] = current_time + 3600
                            
                            # Rotate browser metadata after one day.
                            if session_age > 24 * 3600:
                                set_persistent_session(user_id)
                            
                            return user_data
                    else:
                        # Clear a seven-day-old session.
                        clear_persistent_session()
            except Exception as e:
                # Clear invalid session state.
                clear_persistent_session()
    
    # 3. Migrate signed URL parameters used by earlier versions.
    query_params = st.query_params
    user_id = query_params.get("uid")
    timestamp = query_params.get("ts")
    signature = query_params.get("sig")
    
    if user_id and timestamp and signature:
        try:
            if verify_session_signature(user_id, timestamp, signature, SESSION_SECRET):
                if time.time() - float(timestamp) <= 7 * 24 * 3600:
                    row = fetch_user_info(user_id)
                    if row:
                        user_data = {
                            "id": row["id"],
                            "email": row["email"],
                            "username": row.get("username"),
                            "api_key": row.get("api_key")
                        }
                        st.session_state["user"] = user_data
                        st.session_state["session_valid_until"] = time.time() + 3600
                        
                        # Migrate the valid session to browser storage.
                        set_persistent_session(user_id)
                        
                        # Remove migrated URL parameters.
                        for param in ["uid", "ts", "sig"]:
                            if param in st.query_params:
                                del st.query_params[param]
                        
                        return user_data
        except:
            pass
    
    return None

def require_login():
    user = current_user()
    if not user:
        st.error("Sign in to use this page.")
        col1, col2, col3 = st.columns([1, 2, 1])
        with col1:
            st.page_link("pages/login.py", label="Sign in")
        with col2:
            st.page_link("pages/signup.py", label="Create account")
        with col3:
            st.page_link("app.py", label="Home")
        st.stop()
    return user

def login_user_enhanced(user_id):
    """Initialize the in-memory and persistent signed session."""
    try:
        # 1. Load the user's profile.
        row = fetch_user_info(user_id)
        if not row:
            return False
        
        # 2. Save an in-memory session.
        st.session_state["user"] = {
            "id": row["id"],
            "email": row["email"],
            "username": row.get("username"),
            "api_key": row.get("api_key")
        }
        st.session_state["session_valid_until"] = time.time() + 3600
        
        # 3. Save signed persistent metadata.
        set_persistent_session(user_id)
        
        return True
    except Exception as e:
        st.error(f"Could not initialize the signed-in session: {e}")
        return False

def logout_user_enhanced():
    """Clear in-memory, URL, and browser-cookie session state."""
    try:
        # 1. Clear in-memory state.
        keys_to_remove = ["user", "session_valid_until", "api_key", "browser_session_data"]
        for key in keys_to_remove:
            if key in st.session_state:
                del st.session_state[key]
        
        # 2. Clear persistent browser-cookie metadata.
        clear_persistent_session()
        
        # 3. Remove legacy URL parameters.
        params_to_remove = ["uid", "ts", "sig"]
        for param in params_to_remove:
            if param in st.query_params:
                del st.query_params[param]
        
        # 4. Remove the legacy cookie.
        try:
            controller = CookieController()
            controller.remove(COOKIE_NAME)
            controller.remove(LEGACY_COOKIE_NAME)
        except:
            pass
        
        return True
    except Exception as e:
        st.error(f"Could not clear the signed-in session: {e}")
        return False
