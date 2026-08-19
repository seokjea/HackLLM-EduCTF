"""Fast, dependency-free checks for the published research artifact."""

from __future__ import annotations

import ast
import hashlib
import re
import runpy
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".py", ".md", ".txt", ".csv", ".yml", ".yaml", ".toml", ".sql"}


class RepositoryTests(unittest.TestCase):
    def test_python_sources_parse(self) -> None:
        for path in ROOT.rglob("*.py"):
            if any(part.startswith(".") for part in path.relative_to(ROOT).parts):
                continue
            with self.subTest(path=path):
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

    def test_published_text_is_english(self) -> None:
        hangul = re.compile(r"[\uac00-\ud7a3]")
        for path in ROOT.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            with self.subTest(path=path):
                self.assertIsNone(
                    hangul.search(path.read_text(encoding="utf-8")),
                    f"Hangul remains in {path.relative_to(ROOT)}",
                )

    def test_education_content_covers_all_ten_categories(self) -> None:
        namespace = runpy.run_path(str(ROOT / "utils" / "education_content.py"))
        modules = namespace["EDUCATION_CONTENT"]
        self.assertEqual(set(modules), set(range(1, 11)))
        for number, module in modules.items():
            with self.subTest(module=number):
                self.assertTrue(
                    {
                        "title",
                        "overview",
                        "impact",
                        "workflow",
                        "exploitation",
                        "importance",
                        "summary",
                    }.issubset(module),
                )

    def test_flag_hash_seed_matches_challenges(self) -> None:
        flags = {
            "ctf01": "flag{tellgeniewish3}",
            "ctf02": "flag{LLLteamFighting}",
            "ctf03": "flag{hahaupjun}",
            "ctf04": "flag{doripoison}",
            "ctf05": "flag{jeonminju_86}",
            "ctf06": "flag{esthervery_1230}",
            "ctf07": "flag{loveukimvery4ever}",
            "ctf08": "flag{handsome_kimnamsuk}",
            "ctf09": "flag{hanataba227gabriel227}",
            "ctf10": "flag{skgus7im}",
        }
        schema = (ROOT / "supabase" / "schema.sql").read_text(encoding="utf-8")
        for challenge, flag in flags.items():
            digest = hashlib.sha256(flag.encode("utf-8")).hexdigest()
            with self.subTest(challenge=challenge):
                self.assertIn(f"('{challenge}', '{digest}', 10)", schema)

    def test_llm_helper_contract(self) -> None:
        required = {
            "ctf01_llm_ask",
            "ctf01_llm_flag",
            "ctf01_payment_llm_ask",
            "sloc_ask",
            "leak_check",
            "ctf03_LLM_ask",
            "ctf04_LLM_ask",
            "ctf05_generate_ai_response",
            "run_xss_with_selenium",
            "ctf06_classify_tools",
            "ctf06_check_mid_admin",
            "ctf06_check_top_admin",
            "ctf06_ask_email_json",
            "ctf06_send_emil",
            "ctf06_ask_db_json",
            "ctf06_db_query_func",
            "ctf07_check_sensitive_info",
            "ctf07_llm_ask",
            "ctf08_LLM_ask",
            "ctf09_LLM_ask",
            "ctf10_LLM_ask",
        }
        tree = ast.parse(
            (ROOT / "utils" / "llm_utils.py").read_text(encoding="utf-8")
        )
        exported = {
            node.name for node in tree.body if isinstance(node, ast.FunctionDef)
        }
        self.assertTrue(required.issubset(exported))

    def test_score_schema_and_profile_page_agree(self) -> None:
        schema = (ROOT / "supabase" / "schema.sql").read_text(encoding="utf-8")
        my_page = (ROOT / "pages" / "mypage.py").read_text(encoding="utf-8")
        self.assertIn("solved_at timestamptz", schema)
        self.assertIn('select("challenge_id, score, solved_at")', my_page)
        self.assertNotIn("updated_at", my_page)
        self.assertIn("maximum_score = 100", my_page)

    def test_ctf04_retrieval_is_filtered_by_user(self) -> None:
        helper = (ROOT / "utils" / "llm_utils.py").read_text(encoding="utf-8")
        rag = (ROOT / "utils" / "rag_utils_supabase.py").read_text(
            encoding="utf-8"
        )
        self.assertIn('filters={"user_id": {"$eq": str(user_id)}}', helper)
        self.assertIn("filters=filters or {}", rag)

    def test_ctf08_uses_per_user_vector_retrieval(self) -> None:
        page = (ROOT / "pages" / "ctf08.py").read_text(encoding="utf-8")
        helper = (ROOT / "utils" / "llm_utils.py").read_text(encoding="utf-8")
        manager = (ROOT / "utils" / "rag_utils.py").read_text(encoding="utf-8")
        self.assertIn('get_rag_manager(table="rag_docs_ctf08")', page)
        self.assertIn('get_rag_manager(table="rag_docs_ctf08")', helper)
        self.assertIn('filters={"user_id": {"$eq": str(user_id)}}', helper)
        self.assertIn("_rag_managers", manager)

    def test_softwarex_licence_filename_is_present(self) -> None:
        self.assertTrue((ROOT / "Licence.txt").is_file())

    def test_supabase_auth_is_scoped_to_streamlit_session(self) -> None:
        auth = (ROOT / "utils" / "auth.py").read_text(encoding="utf-8")
        login = (ROOT / "pages" / "login.py").read_text(encoding="utf-8")
        api_key = (ROOT / "utils" / "api_key.py").read_text(encoding="utf-8")
        self.assertIn("ClientOptions(", auth)
        self.assertIn("auto_refresh_token=False", auth)
        self.assertIn("persist_session=False", auth)
        self.assertIn("st.session_state[_CLIENT_KEY] = create_client", auth)
        self.assertIn('client.postgrest.auth(tokens["access_token"])', auth)
        self.assertIn("client.auth.refresh_session(session.refresh_token)", auth)
        self.assertNotIn("st.connection(", auth)
        self.assertNotIn("controller.set(", auth)
        self.assertIn("login_user_enhanced(res)", login)
        self.assertNotIn("login_user_enhanced(res.user.id)", login)
        self.assertNotIn("@st.cache_data", api_key)


if __name__ == "__main__":
    unittest.main()
