"""Dependency-free behavior checks for session-scoped Supabase auth."""

from __future__ import annotations

import importlib.util
import os
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


class FakePostgrest:
    def __init__(self) -> None:
        self.bound_tokens: list[str] = []

    def auth(self, token: str) -> None:
        self.bound_tokens.append(token)


class FakeAuth:
    def __init__(self) -> None:
        self.sign_out_called = False

    def sign_out(self) -> None:
        self.sign_out_called = True


class FakeClient:
    def __init__(self) -> None:
        self.auth = FakeAuth()
        self.postgrest = FakePostgrest()


class FakeClientOptions:
    def __init__(self, **kwargs) -> None:
        self.kwargs = kwargs


def load_auth_module():
    fake_streamlit = types.ModuleType("streamlit")
    fake_streamlit.session_state = {}
    fake_streamlit.query_params = {}
    fake_streamlit.error = lambda *_args, **_kwargs: None
    fake_streamlit.warning = lambda *_args, **_kwargs: None

    created_clients: list[FakeClient] = []
    fake_supabase = types.ModuleType("supabase")

    def create_client(*_args, **_kwargs):
        client = FakeClient()
        created_clients.append(client)
        return client

    fake_supabase.create_client = create_client
    fake_dotenv = types.ModuleType("dotenv")
    fake_dotenv.load_dotenv = lambda: None
    fake_lib = types.ModuleType("supabase.lib")
    fake_options = types.ModuleType("supabase.lib.client_options")
    fake_options.ClientOptions = FakeClientOptions

    module_name = "hackllm_auth_under_test"
    spec = importlib.util.spec_from_file_location(
        module_name,
        ROOT / "utils" / "auth.py",
    )
    module = importlib.util.module_from_spec(spec)
    modules = {
        "streamlit": fake_streamlit,
        "dotenv": fake_dotenv,
        "supabase": fake_supabase,
        "supabase.lib": fake_lib,
        "supabase.lib.client_options": fake_options,
    }
    environment = {
        "SUPABASE_URL": "https://example.supabase.co",
        "SUPABASE_KEY": "header.payload.signature",
    }
    with patch.dict(sys.modules, modules), patch.dict(
        os.environ,
        environment,
        clear=False,
    ):
        spec.loader.exec_module(module)
    return module, fake_streamlit, created_clients


class SessionScopedAuthTests(unittest.TestCase):
    def test_clients_are_not_shared_between_streamlit_sessions(self) -> None:
        auth, streamlit, created = load_auth_module()
        first = auth.get_client()
        self.assertIs(first, auth.get_client())

        streamlit.session_state = {}
        second = auth.get_client()

        self.assertIsNot(first, second)
        self.assertEqual(len(created), 2)

    def test_binding_uses_the_authenticated_access_token(self) -> None:
        auth, streamlit, _created = load_auth_module()
        client = auth.get_client()
        session = types.SimpleNamespace(
            access_token="learner-access-token",
            refresh_token="learner-refresh-token",
            expires_at=4_000_000_000,
        )

        auth._bind_postgrest(client, session)

        self.assertEqual(client.postgrest.bound_tokens, ["learner-access-token"])
        self.assertEqual(
            streamlit.session_state[auth._TOKENS_KEY]["refresh_token"],
            "learner-refresh-token",
        )

    def test_logout_revokes_then_clears_local_auth_state(self) -> None:
        auth, streamlit, _created = load_auth_module()
        client = auth.get_client()
        streamlit.session_state[auth._TOKENS_KEY] = {
            "access_token": "access",
            "refresh_token": "refresh",
        }
        streamlit.session_state["user"] = {"id": "learner-a"}

        self.assertTrue(auth.logout_user_enhanced())

        self.assertTrue(client.auth.sign_out_called)
        self.assertNotIn(auth._CLIENT_KEY, streamlit.session_state)
        self.assertNotIn(auth._TOKENS_KEY, streamlit.session_state)
        self.assertNotIn("user", streamlit.session_state)


if __name__ == "__main__":
    unittest.main()
