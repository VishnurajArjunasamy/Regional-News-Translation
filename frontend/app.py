import streamlit as st

st.set_page_config(
    page_title="Daily Briefing",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── session state init ───────────────────────────────────────────────
if "translation_cache" not in st.session_state:
    st.session_state.translation_cache = {}

if "category_cache" not in st.session_state:
    st.session_state.category_cache = {}

if "page" not in st.session_state:
    st.session_state.page = 0

if "last_cat" not in st.session_state:
    st.session_state.last_cat = "All"

if "selected_article" not in st.session_state:
    st.session_state.selected_article = None

# ── routing ──────────────────────────────────────────────────────────
if st.session_state.selected_article:
    from pages.article import render
    render()
else:
    from pages.home import render
    render()