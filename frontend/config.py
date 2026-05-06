import os
from dotenv import load_dotenv

load_dotenv()


GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
MODEL_NAME = "gemini-2.5-flash"
MAX_TEXT_LENGTH = 5000
MAX_WORD_COUNT = 800


RSS_FEEDS = {
    "The Hindu":      "https://www.thehindu.com/feeder/default.rss",
    "NDTV":           "https://feeds.feedburner.com/ndtvnews-india-news",
    "Indian Express": "https://indianexpress.com/feed/",
}

CATEGORIES = [
    "All",
    "Politics",
    "Sports",
    "Technology",
    "Business",
    "Entertainment",
    "Health",
    "Science",
    "Crime",
    "International",
    "Environment",
]

# labels passed to BART MNLI (excludes "All")
CLASSIFY_LABELS = CATEGORIES[1:]

LANGUAGES = ["Tamil", "Telugu", "Kannada", "Marathi", "Bengali"]