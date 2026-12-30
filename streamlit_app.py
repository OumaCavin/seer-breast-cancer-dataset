"""SEER Breast Cancer Clustering Explorer.

Entry point for the Streamlit application. The page registry below defines the
navigation structure; each page module lives under ``app/pages/`` and is run
inside the same script context.
"""

from __future__ import annotations

import streamlit as st

from app.config import APP_AUTHOR, APP_REPOSITORY, APP_TITLE
from app.theme import inject_css, render_footer

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()

navigation = st.navigation(
    [
        st.Page("app/pages/overview.py", title="Overview", icon="🏥", default=True),
        st.Page("app/pages/data_explorer.py", title="Data Explorer", icon="🔎"),
        st.Page("app/pages/cluster_explorer.py", title="Cluster Explorer", icon="🧬"),
        st.Page("app/pages/algorithm_comparison.py", title="Algorithm Comparison", icon="📊"),
        st.Page("app/pages/clinical_insights.py", title="Clinical Insights", icon="🩻"),
        st.Page("app/pages/methodology.py", title="Methodology", icon="📚"),
    ]
)

with st.sidebar:
    st.markdown("---")
    st.markdown(
        f"**{APP_TITLE}**  \n"
        f"Analysis by {APP_AUTHOR}  \n"
        f"SEER November 2017 release"
    )
    st.markdown(
        f"[Source repository]({APP_REPOSITORY})",
        help="Open the full analysis notebook and documentation on GitHub",
    )

navigation.run()
render_footer()
