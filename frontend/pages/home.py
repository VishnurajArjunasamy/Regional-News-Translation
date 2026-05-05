import streamlit as st
from rss_fetcher import fetch_all_articles
from config import CATEGORIES

def render():
    st.markdown("## 📰 Daily Briefing")
    st.caption("Live Indian news — The Hindu · NDTV · Indian Express")

    articles = fetch_all_articles()

    # ── Category filter ──────────────────────────────────────────────
    selected_cat = st.pills(
        "Filter by category",
        options=CATEGORIES,
        default="All",
        label_visibility="collapsed"
    )

    if selected_cat != "All":
        articles = [a for a in articles if selected_cat.lower() in a["category"].lower()]

    st.divider()

    if not articles:
        st.info("No articles found for this category.")
        return

    # ── Article grid ─────────────────────────────────────────────────
    cols = st.columns(3, gap="medium")
    for i, article in enumerate(articles):
        with cols[i % 3]:
            with st.container(border=True):
                if article["image"]:
                    st.image(article["image"], use_container_width=True)

                # category badge + source
                st.markdown(
                    f"`{article['category']}` &nbsp; **{article['source']}**",
                    unsafe_allow_html=True
                )

                st.markdown(f"**{article['title']}**")
                st.caption(article["published"])

                if st.button("Read article →", key=f"art_{i}"):
                    st.session_state.selected_article = article
                    st.rerun()