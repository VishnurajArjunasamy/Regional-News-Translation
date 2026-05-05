import feedparser
import streamlit as st
from datetime import datetime
from config import RSS_FEEDS

@st.cache_data(ttl=300)   # refresh every 5 minutes
def fetch_all_articles() -> list[dict]:
    articles = []
    for source, url in RSS_FEEDS.items():
        feed = feedparser.parse(url)
        for entry in feed.entries:
            # extract image from media_content or enclosure
            image = None
            if hasattr(entry, "media_content") and entry.media_content:
                image = entry.media_content[0].get("url")
            elif hasattr(entry, "enclosures") and entry.enclosures:
                image = entry.enclosures[0].get("href")

            # parse category from feed tag
            category = "General"
            if hasattr(entry, "tags") and entry.tags:
                category = entry.tags[0].term.strip().title()

            # parse publish time
            published = ""
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                published = datetime(*entry.published_parsed[:6]).strftime("%d %b %Y, %I:%M %p")

            articles.append({
                "title":     entry.get("title", ""),
                "url":       entry.get("link", ""),
                "summary":   entry.get("summary", ""),
                "content":   entry.get("content", [{}])[0].get("value", entry.get("summary", "")),
                "image":     image,
                "category":  category,
                "source":    source,
                "published": published,
            })

    return articles[:30]