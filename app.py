from pathlib import Path

import streamlit as st

from app_state import initialize_session_state
from app_style import apply_app_styling


ASSETS_DIR = Path(__file__).resolve().parent / "assets"


def main() -> None:
    st.set_page_config(
        page_title="SQL Query Agent",
        page_icon=str(ASSETS_DIR / "favicon-dark-64.png"),
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    initialize_session_state()
    apply_app_styling()

    pages = [
        st.Page(
            "pages/query_workspace.py",
            title="Query Workspace",
            default=True,
        ),
        st.Page(
            "pages/schema_explorer.py",
            title="Schema Explorer",
        ),
        st.Page(
            "pages/learn_sql.py",
            title="Learn SQL",
        ),
        st.Page(
            "pages/history.py",
            title="History",
        ),
    ]
    navigation = st.navigation(pages, position="top")
    navigation.run()


if __name__ == "__main__":
    main()
