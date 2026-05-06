import streamlit as st
from translator import translate_article
from rss_fetcher import fetch_full_article
from config import LANGUAGES

TRANSLATION_FAIL_PREFIX = "[Translation failed"

ARTICLE_CSS = """
<style>
.article-body {
    max-width: 720px;
    margin: 0 auto;
    font-size: 1.08rem;
    line-height: 1.85;
    color: inherit;
}
.article-body p {
    margin-bottom: 1.2em;
}
.article-body p:first-of-type::first-letter {
    float: left;
    font-size: 3.2em;
    line-height: 0.85;
    margin: 0.05em 0.1em 0 0;
    font-weight: 700;
}
.article-image {
    display: flex;
    justify-content: center;
    margin: 1.5rem 0;
}
.article-image img {
    max-width: 55%;
    border-radius: 10px;
    object-fit: cover;
}
</style>
"""


def get_translation(url_key: str, text: str, lang: str) -> str:
    cache     = st.session_state.translation_cache
    cache_key = (url_key, lang)
    if cache_key not in cache:
        cache[cache_key] = translate_article(text, lang)
    return cache[cache_key]


def format_body(text: str) -> str:
    if not text:
        return ""
    if "<p>" in text or "<div>" in text:
        return f'<div class="article-body">{text}</div>'
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    html = "".join(f"<p>{p}</p>" for p in paragraphs)
    return f'<div class="article-body">{html}</div>'


def render():
    article = st.session_state.selected_article

    st.markdown(ARTICLE_CSS, unsafe_allow_html=True)

    # ── back button ──────────────────────────────────────────────────
    if st.button("← Back to Home"):
        st.session_state.selected_article = None
        st.rerun()

    st.divider()

    # ── language selector ─────────────────────────────────────────────
    lang_choice = st.radio(
        "Read in language:",
        options=["English"] + LANGUAGES,
        horizontal=True,
        index=0
    )

    title_key = f"{article['url']}__title"
    body_key  = f"{article['url']}__body"

    # ── handle retry button clicks BEFORE rendering ───────────────────
    # clear bad cache entries so get_translation() fetches fresh below
    if st.session_state.pop("retry_title", False):
        st.session_state.translation_cache.pop((title_key, lang_choice), None)

    if st.session_state.pop("retry_body", False):
        st.session_state.translation_cache.pop((body_key, lang_choice), None)

    # ── fetch full article body ───────────────────────────────────────
    full_content_cache = st.session_state.setdefault("full_content_cache", {})
    if article["url"] not in full_content_cache:
        with st.spinner("Loading full article…"):
            full_text = fetch_full_article(article["url"])
            full_content_cache[article["url"]] = full_text

    raw_text  = full_content_cache.get(article["url"]) or article.get("content")
    raw_title = article["title"]

    # ── resolve display content ───────────────────────────────────────
    if lang_choice == "English":
        display_title = raw_title
        display_body  = raw_text
        title_failed  = False
        body_failed   = False
    else:
        with st.spinner(f"Translating to {lang_choice}…"):
            display_title = get_translation(title_key, raw_title, lang_choice)
            display_body  = get_translation(body_key, raw_text, lang_choice) if raw_text else None

        title_failed = display_title.startswith(TRANSLATION_FAIL_PREFIX)
        body_failed  = bool(display_body and display_body.startswith(TRANSLATION_FAIL_PREFIX))

    # ── header ────────────────────────────────────────────────────────
    st.markdown(
        f"`{article.get('category', 'General')}` &nbsp; "
        f"**{article['source']}** · {article['published']}",
        unsafe_allow_html=True
    )

    if title_failed:
        st.warning("Title translation failed.")
        if st.button("↺ Retry title translation", key="btn_retry_title"):
            st.session_state["retry_title"] = True
            st.rerun()
        st.markdown(f"## {raw_title}")
    else:
        st.markdown(f"## {display_title}")

    # ── centered image ────────────────────────────────────────────────
    if article["image"]:
        st.markdown(
            f'<div class="article-image"><img src="{article["image"]}" /></div>',
            unsafe_allow_html=True
        )

    st.divider()

    # ── body ──────────────────────────────────────────────────────────
    if not raw_text:
        st.info("Full article content could not be retrieved.")
        st.markdown(
            f"[Read full article on {article['source']} ↗]({article['url']})",
            unsafe_allow_html=True
        )
    elif body_failed:
        st.warning("Article translation failed.")
        if st.button("↺ Retry body translation", key="btn_retry_body"):
            st.session_state["retry_body"] = True
            st.rerun()
        st.caption("Showing original English while translation is unavailable:")
        st.markdown(format_body(raw_text), unsafe_allow_html=True)
    else:
        st.markdown(format_body(display_body), unsafe_allow_html=True)

    # ── source link ───────────────────────────────────────────────────
    st.divider()
    st.markdown(
        f"[Read original article on {article['source']} ↗]({article['url']})",
        unsafe_allow_html=True
    )