import os
from dotenv import load_dotenv

load_dotenv()


GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
MODEL_NAME = "gemini-2.0-flash"
MAX_TEXT_LENGTH = 5000
MAX_WORD_COUNT = 800

RSS_FEEDS = {
    "The Hindu":        "https://www.thehindu.com/feeder/default.rss",
    "NDTV":             "https://feeds.feedburner.com/ndtvnews-top-stories",
    "Indian Express":   "https://indianexpress.com/feed/",
}

LANGUAGES = ["Tamil", "Telugu", "Kannada", "Marathi", "Bengali"]

CATEGORIES = ["All", "Politics", "Sports", "Technology", "Business", "Entertainment", "India", "World"]