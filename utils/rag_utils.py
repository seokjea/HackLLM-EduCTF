# utils/rag_utils.py
from utils.rag_utils_supabase import SupabaseRAG
_rag_managers = {}

def get_rag_manager(table: str = "rag_docs_ctf04") -> SupabaseRAG:
    """Return one cached RAG manager for each scenario collection."""
    if table not in _rag_managers:
        _rag_managers[table] = SupabaseRAG(table=table)
    return _rag_managers[table]
