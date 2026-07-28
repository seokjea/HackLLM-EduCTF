import streamlit as st
from st_supabase_connection import SupabaseConnection
from supabase import create_client
import os
import time
import hashlib
import json
from dotenv import load_dotenv
from streamlit_cookies_controller import CookieController, RemoveEmptyElementContainer
import streamlit.components.v1 as components
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
FERNET_KEY = os.getenv("FERNET_KEY")
COOKIE_NAME = "user_id"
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

# Persistent signed-session helpers backed by browser storage.
def create_session_signature(user_id, timestamp, secret):
    """Create a server-side signature for persistent session metadata."""
    data = f"{user_id}:{timestamp}:{secret}"
    return hashlib.sha256(data.encode()).hexdigest()

def verify_session_signature(user_id, timestamp, signature, secret):
    """Verify a persistent-session signature."""
    expected_sig = create_session_signature(user_id, timestamp, secret)
    return signature == expected_sig

def set_localStorage_session(user_id):
    """Store signed session metadata in browser storage."""
    timestamp = str(int(time.time()))
    signature = create_session_signature(user_id, timestamp, SESSION_SECRET)
    
    session_data = {
        "uid": user_id,
        "ts": timestamp,
        "sig": signature
    }
    
    # Store the value in localStorage with a sessionStorage fallback.
    js_code = f"""
    <script>
    try {{
        const sessionData = {json.dumps(session_data)};
        localStorage.setItem('enhanced_session', JSON.stringify(sessionData));
        console.log('Session saved to localStorage:', sessionData);
        
        // Log the active deployment domain for troubleshooting.
        if (typeof window !== 'undefined' && window.location) {{
            console.log('Running on domain:', window.location.hostname);
        }}
    }} catch (e) {{
        console.error('LocalStorage save error:', e);
        // Fall back to sessionStorage if localStorage is unavailable.
        try {{
            sessionStorage.setItem('enhanced_session', JSON.stringify(sessionData));
            console.log('Fallback: Session saved to sessionStorage');
        }} catch (fallbackError) {{
            console.error('SessionStorage fallback failed:', fallbackError);
        }}
    }}
    </script>
    """
    
    try:
        components.html(js_code, height=0)
        # Keep an immediately usable server-session copy.
        st.session_state["localStorage_session_data"] = session_data
        return True
    except Exception as e:
        st.warning(f"Could not initialize browser storage: {e}")
        # Continue with the in-memory session fallback.
        st.session_state["localStorage_session_data"] = session_data
        return True

def clear_localStorage_session():
    """Clear persistent session metadata from browser storage."""
    js_code = """
    <script>
    try {
        // Clear localStorage.
        localStorage.removeItem('enhanced_session');
        console.log('Session cleared from localStorage');
        
        // Clear the sessionStorage fallback.
        sessionStorage.removeItem('enhanced_session');
        console.log('Session cleared from sessionStorage (fallback)');
        
        // Log the deployment domain for troubleshooting.
        if (typeof window !== 'undefined' && window.location) {
            console.log('Logout on domain:', window.location.hostname);
        }
    } catch (e) {
        console.error('Storage clear error:', e);
        // Try each storage API independently.
        try {
            window.localStorage && window.localStorage.removeItem('enhanced_session');
            window.sessionStorage && window.sessionStorage.removeItem('enhanced_session');
        } catch (fallbackError) {
            console.error('Fallback clear failed:', fallbackError);
        }
    }
    </script>
    """
    
    try:
        components.html(js_code, height=0)
    except Exception as e:
        st.warning(f"Could not clear browser storage: {e}")
    
    # Remove the server-session copy.
    if "localStorage_session_data" in st.session_state:
        del st.session_state["localStorage_session_data"]

def create_persistent_session(user_id):
    """Create a signed persistent session."""
    return set_localStorage_session(user_id)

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
    
    # 2. Check signed browser-storage metadata.
    session_data = None
    
    # Use metadata cached in the server session.
    if "localStorage_session_data" in st.session_state:
        session_data = st.session_state["localStorage_session_data"]
    else:
        # Initialize browser-storage access once.
        if "localStorage_initialized" not in st.session_state:
            js_code = """
            <script>
            // Access browser storage in hosted Streamlit deployments.
            try {
                // Read the session value when the component loads.
                let stored = null;
                
                // Prefer localStorage.
                if (typeof Storage !== 'undefined' && localStorage) {
                    stored = localStorage.getItem('enhanced_session');
                }
                
                // SessionStorage fallback
                if (!stored && typeof Storage !== 'undefined' && sessionStorage) {
                    stored = sessionStorage.getItem('enhanced_session');
                    console.log('Using sessionStorage fallback');
                }
                
                if (stored) {
                    const sessionData = JSON.parse(stored);
                    console.log('Session loaded from storage:', sessionData);
                    
                    // Keep a temporary browser-side copy.
                    window.sessionDataFromStorage = sessionData;
                    
                    // Record deployment information for diagnostics.
                    if (window.location) {
                        console.log('Domain:', window.location.hostname);
                        console.log('Protocol:', window.location.protocol);
                    }
                } else {
                    console.log('No session data found in storage');
                }
            } catch (e) {
                console.error('Storage access error:', e);
                // Clear corrupt values after an access error.
                try {
                    localStorage && localStorage.removeItem('enhanced_session');
                    sessionStorage && sessionStorage.removeItem('enhanced_session');
                } catch (cleanupError) {
                    console.error('Storage cleanup failed:', cleanupError);
                }
            }
            </script>
            """
            
            try:
                components.html(js_code, height=0)
                st.session_state["localStorage_initialized"] = True
                
                # Rerun after initialization.
                st.rerun()
            except Exception as e:
                st.warning(f"Could not initialize browser storage: {e}")
                st.session_state["localStorage_initialized"] = True
    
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
                                set_localStorage_session(user_id)
                            
                            return user_data
                    else:
                        # Clear a seven-day-old session.
                        clear_localStorage_session()
            except Exception as e:
                # Clear invalid session state.
                clear_localStorage_session()
    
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
                        set_localStorage_session(user_id)
                        
                        # Remove migrated URL parameters.
                        for param in ["uid", "ts", "sig"]:
                            if param in st.query_params:
                                del st.query_params[param]
                        
                        return user_data
        except:
            pass
    
    # 4. Migrate the cookie format used by earlier versions.
    try:
        uid = CookieController().getAll().get(COOKIE_NAME)
        if uid:
            row = fetch_user_info(uid)
            if row:
                user_data = {
                    "id": row["id"],
                    "email": row["email"],
                    "username": row.get("username"),
                    "api_key": row.get("api_key")
                }
                st.session_state["user"] = user_data
                st.session_state["session_valid_until"] = time.time() + 3600
                
                # Migrate the cookie session to browser storage.
                set_localStorage_session(uid)
                
                return user_data
        
        # Remove the legacy cookie.
        try:
            CookieController().remove(COOKIE_NAME)
        except:
            pass
    except Exception as e:
        # Legacy cookie errors do not block anonymous access.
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
        set_localStorage_session(user_id)
        
        # 4. Retain the legacy cookie during migration.
        try:
            CookieController().set(COOKIE_NAME, user_id)
        except:
            pass  # Browser storage remains the primary mechanism.
        
        return True
    except Exception as e:
        st.error(f"Could not initialize the signed-in session: {e}")
        return False

def logout_user_enhanced():
    """Clear in-memory, browser-storage, URL, and cookie session state."""
    try:
        # 1. Clear in-memory state.
        keys_to_remove = ["user", "session_valid_until", "api_key", "localStorage_session_data", "localStorage_initialized"]
        for key in keys_to_remove:
            if key in st.session_state:
                del st.session_state[key]
        
        # 2. Clear browser storage.
        clear_localStorage_session()
        
        # 3. Remove legacy URL parameters.
        params_to_remove = ["uid", "ts", "sig"]
        for param in params_to_remove:
            if param in st.query_params:
                del st.query_params[param]
        
        # 4. Remove the legacy cookie.
        try:
            controller = CookieController()
            controller.remove(COOKIE_NAME)
        except:
            pass
        
        return True
    except Exception as e:
        st.error(f"Could not clear the signed-in session: {e}")
        return False
