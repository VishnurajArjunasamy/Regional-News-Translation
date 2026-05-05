import feedparser
from newspaper import Article
from config import RSS_FEEDS, ARTICLES_PER_FEED
import time


def fetch_full_text(url: str) -> str:
    """Follow article link and extract full body using newspaper3k."""
    try:
        art = Article(url, language="en")
        art.download()
        art.parse()
        text = art.text.strip()
        return text if len(text) > 50 else ""   # reject near-empty extractions
    except Exception as e:
        print(f"    [newspaper3k failed] {url[:60]} → {e}")
        return ""


def fetch_articles(feeds: list[str], per_feed: int = 10) -> list[dict]:
    articles = []

    for feed_url in feeds:
        print(f"\nFetching feed: {feed_url}")
        feed = feedparser.parse(feed_url)
        feed_title = feed.feed.get("title", "Unknown Source")

        for i, entry in enumerate(feed.entries[:per_feed]):
            print(f"  [{i+1}/{per_feed}] {entry.title[:60]}...")

            # Try newspaper3k full extraction first
            full_text = fetch_full_text(entry.link)

            # Fallback to RSS summary if extraction fails
            if not full_text:
                full_text = entry.get("summary", "")
                print(f"    → Fell back to RSS summary ({len(full_text.split())} words)")
            else:
                print(f"    → Extracted full text ({len(full_text.split())} words)")

            articles.append({
                "title":        entry.title,
                "text":         full_text,
                "link":         entry.link,
                "source":       feed_title,
                "published":    entry.get("published", ""),
                "rss_summary":  entry.get("summary", ""),
                "word_count":   len(full_text.split()),
                "is_full_text": bool(full_text and full_text != entry.get("summary", ""))
            })

            # time.sleep(0.5)   # polite delay between requests

    return articles

if __name__ == "__main__":
    articles = fetch_articles(RSS_FEEDS, per_feed=3)

    print(f"\n{'='*60}")
    print(f"Total articles fetched: {len(articles)}")
    print(f"{'='*60}")

    for art in articles:
        print(f"\nTitle   : {art['title']}")
        print(f"Source  : {art['source']}")
        print(f"Words   : {art['word_count']}")
        print(f"FullText: {art['is_full_text']}")
        print(f"Preview : {art['text'][:200]}...")
        print(f"Link    : {art['link']}")