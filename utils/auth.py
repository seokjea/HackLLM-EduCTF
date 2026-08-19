"""Supabase authentication scoped to one Streamlit browser session."""

from __future__ import annotations

import os
import time
from typing import Any

from dotenv import load_dotenv
import streamlit as st
from supabase import create_client
from supabase.lib.client_options import ClientOptions


load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

_CLIENT_KEY = "_supabase_client"
_TOKENS_KEY = "_supabase_tokens"
_REFRESH_MARGIN_SECONDS = 60

def _require_supabase_configuration() -> None:
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError("SUPABASE_URL and SUPABASE_KEY must be configured.")


def get_client():
    """Return a mutable Supabase client owned by this Streamlit session only."""
    _require_supabase_configuration()
    if _CLIENT_KEY not in st.session_state:
        # supabase-py 1.0.3 stores mutable auth state on the client. A client
        # cached by st.connection/cache_resource can therefore expose one
        # learner's JWT to another Streamlit session. A fresh ClientOptions also
        # creates private in-memory auth storage. Background refresh and client
        # persistence are disabled because this module manages both explicitly.
        options = ClientOptions(
            auto_refresh_token=False,
            persist_session=False,
        )
        st.session_state[_CLIENT_KEY] = create_client(
            SUPABASE_URL,
            SUPABASE_KEY,
            options=options,
        )
    return st.session_state[_CLIENT_KEY]


def get_admin_client_direct():
    """Create a short-lived server-side service-role client."""
    key = os.getenv("SB_SERVICE_ROLE_KEY")
    if not SUPABASE_URL or not key:
        raise RuntimeError(
            "SUPABASE_URL and SB_SERVICE_ROLE_KEY must be configured."
        )
    return create_client(SUPABASE_URL, key)


def _token_dict(session: Any) -> dict[str, Any]:
    access_token = getattr(session, "access_token", None)
    refresh_token = getattr(session, "refresh_token", None)
    if not access_token or not refresh_token:
        raise ValueError("The Supabase response did not contain a token pair.")
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "expires_at": getattr(session, "expires_at", None),
    }


def _bind_postgrest(client: Any, session: Any) -> dict[str, Any]:
    """Attach the verified access JWT so Postgres RLS sees auth.uid()."""
    tokens = _token_dict(session)
    # supabase-py 1.0.3 does not propagate GoTrue auth changes to its
    # PostgREST client, so this binding is required after login and refresh.
    client.postgrest.auth(tokens["access_token"])
    st.session_state[_TOKENS_KEY] = tokens
    return tokens


def _drop_auth_state(*, drop_client: bool) -> None:
    for key in (_TOKENS_KEY, "user", "api_key", "edit_mode"):
        st.session_state.pop(key, None)
    if drop_client:
        st.session_state.pop(_CLIENT_KEY, None)


def _remove_legacy_query_params() -> None:
    for parameter in ("uid", "ts", "sig"):
        if parameter in st.query_params:
            del st.query_params[parameter]


def _clear_legacy_auth_metadata() -> None:
    """Discard server-side remnants of releases before v1.0.3.

    Old browser cookies are deliberately ignored and can no longer establish an
    authenticated session because this module never reads them.
    """
    st.session_state.pop("browser_session_data", None)
    _remove_legacy_query_params()


def _restore_auth_session() -> Any | None:
    """Restore or refresh auth using server-side Streamlit session state."""
    client = get_client()
    tokens = st.session_state.get(_TOKENS_KEY)

    try:
        # The client object survives ordinary Streamlit reruns. Because auth
        # persistence is disabled, get_session() reads only this client's
        # private memory and cannot discover another learner's session.
        session = client.auth.get_session()
    except Exception:
        session = None

    if session is None and tokens:
        try:
            response = client.auth.set_session(
                tokens["access_token"],
                tokens["refresh_token"],
            )
            session = response.session
        except Exception:
            _drop_auth_state(drop_client=True)
            return None

    if session is None:
        _drop_auth_state(drop_client=False)
        return None

    # Refresh shortly before expiry and immediately rebind the rotated access
    # token. This avoids a request racing the JWT expiry boundary.
    expires_at = getattr(session, "expires_at", None)
    if expires_at and int(expires_at) <= int(time.time()) + _REFRESH_MARGIN_SECONDS:
        try:
            response = client.auth.refresh_session(session.refresh_token)
            session = response.session
        except Exception:
            _drop_auth_state(drop_client=True)
            return None

    if session is None:
        _drop_auth_state(drop_client=True)
        return None

    _bind_postgrest(client, session)
    return session


def _user_dict(client: Any, auth_user: Any) -> dict[str, Any]:
    user_id = str(getattr(auth_user, "id"))
    email = getattr(auth_user, "email", None)
    username = None
    try:
        rows = (
            client.table("profiles")
            .select("id,email,username")
            .eq("id", user_id)
            .limit(1)
            .execute()
            .data
        )
        if rows:
            email = rows[0].get("email") or email
            username = rows[0].get("username")
    except Exception:
        # The GoTrue identity remains valid if the profile query is temporarily
        # unavailable. Page-level database operations can report their errors.
        pass
    return {
        "id": user_id,
        "email": email,
        "username": username,
    }


def current_user() -> dict[str, Any] | None:
    """Return the user authenticated by this session's Supabase token pair."""
    try:
        session = _restore_auth_session()
    except RuntimeError:
        return None
    if session is None or session.user is None:
        return None

    authenticated_id = str(session.user.id)
    cached = st.session_state.get("user")
    if isinstance(cached, dict) and str(cached.get("id")) == authenticated_id:
        return cached

    user = _user_dict(get_client(), session.user)
    st.session_state["user"] = user
    return user


def require_login() -> dict[str, Any]:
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


def login_user_enhanced(auth_response: Any) -> bool:
    """Activate a Supabase password-login response in this Streamlit session."""
    try:
        session = getattr(auth_response, "session", None)
        if session is None or session.user is None:
            return False
        client = get_client()
        _bind_postgrest(client, session)
        st.session_state["user"] = _user_dict(client, session.user)
        # No auth token is written to a browser cookie or URL. A browser
        # reconnect or server restart intentionally requires a new sign-in.
        _clear_legacy_auth_metadata()
        return True
    except Exception as error:
        st.error(f"Could not initialize the signed-in session: {error}")
        return False


def logout_user_enhanced() -> bool:
    """Clear all per-session Supabase and legacy authentication state."""
    client = st.session_state.get(_CLIENT_KEY)
    sign_out_error = None
    try:
        if client is not None:
            client.auth.sign_out()
    except Exception as error:
        sign_out_error = error
    finally:
        _clear_legacy_auth_metadata()
        _drop_auth_state(drop_client=True)

    if sign_out_error is not None:
        st.warning(
            "Signed out locally, but server-side token revocation could not "
            "be confirmed."
        )
    return True
