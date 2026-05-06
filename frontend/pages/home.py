import streamlit as st
from rss_fetcher import fetch_all_articles, classify_article
from config import CATEGORIES

PAGE_SIZE = 30

# CSS injection for card height
st.markdown("""
<style>
/* fixed image height */
[data-testid="stImage"] img {
    height: 180px;
    object-fit: cover;
    width: 100%;
    border-radius: 8px;
}

/* equal height cards using flexbox */
[data-testid="stHorizontalBlock"] {
    align-items: stretch;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    min-height: 380px;
    max-height: 460px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    height: 100%;
}

/* stretch inner block to fill card */
[data-testid="stVerticalBlockBorderWrapper"] > div {
    display: flex;
    flex-direction: column;
    height: 100%;
}
</style>
""", unsafe_allow_html=True)


def render():
    st.markdown("## 📰 Daily Briefing")
    st.caption("Live Indian news — The Hindu · NDTV · Indian Express")

    articles = fetch_all_articles()

    # ── category filter using pills ──────────────────────────────────
    selected_cat = st.pills(
        "Category",
        options=CATEGORIES,
        default="All",
        label_visibility="collapsed"
    )

    # reset page when category changes
    if st.session_state.last_cat != selected_cat:
        st.session_state.page = 0
        st.session_state.last_cat = selected_cat

    # ── apply cached categories before filtering ─────────────────────
    for a in articles:
        if a["url"] in st.session_state.category_cache:
            a["category"] = st.session_state.category_cache[a["url"]]

    if selected_cat != "All":
        articles = [
            a for a in articles
            if a["category"] == selected_cat
        ]

    # ── pagination slice ─────────────────────────────────────────────
    total = len(articles)
    page  = st.session_state.page
    start = page * PAGE_SIZE
    end   = start + PAGE_SIZE
    paged = articles[start:end]

    st.divider()

    if not paged:
        st.info("No articles found. Categories may still be loading — select 'All' first.")
        return

    # ── article grid ─────────────────────────────────────────────────
    cols = st.columns(3, gap="medium")

    for i, article in enumerate(paged):
        with cols[i % 3]:
            with st.container(border=True):
                img = article["image"] if article["image"] else "./assets/images/placeholder.png"
                st.image(img, width="stretch")

                cat = st.session_state.category_cache.get(article["url"])
                badge = f"`{cat}`" if cat else "`⏳ Classifying…`"
                st.markdown(
                    f"{badge} &nbsp; **{article['source']}**",
                    unsafe_allow_html=True
                )

                # truncate title to 2 lines worth
                title = article["title"]
                if len(title) > 100:
                    title = title[:97] + "…"

                st.markdown(f"**{title}**")
                st.caption(article["published"])

                if st.button("Read article →", key=f"art_{start + i}"):
                    st.session_state.selected_article = article
                    st.rerun()

    # ── classify uncached articles on current page ────────────────────
    uncached = [
        a for a in paged
        if a["url"] not in st.session_state.category_cache
    ]
    if uncached:
        for a in uncached:
            classify_article(a["url"], a["title"])
        st.rerun()

    # ── pagination controls ───────────────────────────────────────────
    st.divider()
    col_prev, col_info, col_next = st.columns([1, 2, 1])

    with col_prev:
        if page > 0:
            if st.button("← Previous"):
                st.session_state.page -= 1
                st.rerun()

    with col_info:
        st.caption(f"Showing {start + 1}–{min(end, total)} of {total} articles")

    with col_next:
        if end < total:
            if st.button("Next →"):
                st.session_state.page += 1
                st.rerun()