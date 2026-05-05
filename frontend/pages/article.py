import streamlit as st
from translator import translate_article
from config import LANGUAGES

def render():
    article = st.session_state.selected_article

    # ── Back button ──────────────────────────────────────────────────
    if st.button("← Back to Home"):
        st.session_state.selected_article = None
        st.rerun()

    st.divider()

    # ── Article header ───────────────────────────────────────────────
    st.markdown(
        f"`{article['category']}` &nbsp; **{article['source']}** · {article['published']}",
        unsafe_allow_html=True
    )
    st.markdown(f"## {article['title']}")

    if article["image"]:
        st.image(article["image"], use_container_width=True)

    # ── Language selector ─────────────────────────────────────────────
    lang_choice = st.radio(
        "Read in language:",
        options=["English"] + LANGUAGES,
        horizontal=True,
        index=0
    )

    st.divider()

    # ── Content display ───────────────────────────────────────────────
    raw_text = article["content"] or article["summary"]

    if lang_choice == "English":
        st.markdown(raw_text, unsafe_allow_html=True)
    else:
        cache_key = (article["url"], lang_choice)

        if cache_key not in st.session_state.translation_cache:
            with st.spinner(f"Translating to {lang_choice}…"):
                translated = translate_article(raw_text, lang_choice)
                st.session_state.translation_cache[cache_key] = translated

        st.markdown(
            st.session_state.translation_cache[cache_key],
            unsafe_allow_html=True
        )

    # ── Original source link ──────────────────────────────────────────
    st.divider()
    st.markdown(f"[Read original article ↗]({article['url']})", unsafe_allow_html=True)