import feedparser
import streamlit as st
from datetime import datetime
from config import RSS_FEEDS, CLASSIFY_LABELS


@st.cache_resource
def load_classifier():
    from transformers import pipeline
    return pipeline(
        "zero-shot-classification",
        model="facebook/bart-large-mnli",
        device=-1        # CPU
    )


def classify_article(article_url: str, text: str) -> str:
    cache = st.session_state.setdefault("category_cache", {})
    if article_url not in cache:
        classifier = load_classifier()
        result = classifier(text[:512], candidate_labels=CLASSIFY_LABELS)
        cache[article_url] = result["labels"][0]
    return cache[article_url]


@st.cache_data(ttl=300)
def fetch_all_articles() -> list[dict]:
    articles = []

    for source, url in RSS_FEEDS.items():
        feed = feedparser.parse(url)

        for entry in feed.entries[:10]: # Fetch max 10 articles per feed
            # ── image ─────────────────────────────────────────────────
            image = None
            if hasattr(entry, "media_content") and entry.media_content:
                image = entry.media_content[0].get("url")
            elif hasattr(entry, "media_thumbnail") and entry.media_thumbnail:
                # Indian Express uses <media:thumbnail>
                image = entry.media_thumbnail[0].get("url")
            elif hasattr(entry, "enclosures") and entry.enclosures:
                image = entry.enclosures[0].get("href")

            # ── publish time ──────────────────────────────────────────
            published = ""
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                published = datetime(
                    *entry.published_parsed[:6]
                ).strftime("%d %b %Y, %I:%M %p")

            title = entry.get("title", "").strip()
            if not title:
                continue

            # ── content: full body → description → empty fallback ─────
            content = ""
            content_list = entry.get("content", [])
            if content_list:
                content = content_list[0].get("value", "").strip()

            if not content:
                content = entry.get("summary", "").strip()

            # Indian Express feeds sometimes have empty content entirely
            # fall back to article link so article page can show a message
            if not content:
                content = None

            articles.append({
                "title":     title,
                "url":       entry.get("link", ""),
                "content":   content,
                "image":     image,
                "category":  None,
                "source":    source,
                "published": published,
            })

    return articles


from newspaper import Article as NewspaperArticle

def fetch_full_article(url: str) -> str | None:
    try:
        article = NewspaperArticle(url)
        article.download()
        article.parse()
        return article.text.strip() if article.text else None
    except Exception as e:
        print(f"[fetch_full_article] failed for {url}: {e}")
        return None