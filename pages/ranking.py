import streamlit as st
import pandas as pd
from utils.auth import get_client, require_login
from utils.ui import render_sidebar_menu

st.set_page_config(page_title="Leaderboard", page_icon="🏆")

user = require_login()

render_sidebar_menu()

st.header("🏆 Leaderboard")

supabase = get_client()

# The database view exposes only display names and aggregate scores.
rows = (
    supabase.table("leaderboard")
    .select("username, score")
    .order("score", desc=True)
    .execute()
    .data
)
leaderboard = pd.DataFrame(rows)

if leaderboard.empty:
    st.warning("There is not enough score data yet.")
else:
    leaderboard["rank"] = range(1, len(leaderboard) + 1)
    df_display = leaderboard[["rank", "username", "score"]].rename(
        columns={"rank": "Rank", "username": "Username", "score": "Total score"}
    )
    st.dataframe(df_display, use_container_width=True)
