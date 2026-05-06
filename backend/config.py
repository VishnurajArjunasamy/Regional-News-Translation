import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

MODEL_NAME = "gemini-2.0-flash"

LANGUAGES = {
    "Telugu":  "te",
    "Hindi":   "hi",
    "Tamil":   "ta",
    "Marathi": "mr",
    "Bengali": "bn",
    "Kannada":'kn'
}

# CATEGORIES = ["Politics", "Sports", "Technology", "Business", "Entertainment"]

RSS_FEEDS = [
    "https://www.thehindu.com/feeder/default.rss",
    "https://feeds.feedburner.com/ndtvnews-top-stories",
    "https://indianexpress.com/feed/"
]

# List of categories available in IndicNews Dataset
ALL_CATEGORIES = ['Auto', 'Bhakti', 'Business', 'Cinema', 'Covid', 'Crime',
 'Editorial', 'Education', 'Elections', 'Entertainment',
 'Fashion', 'Health', 'India', 'International', 'Jobs',
 'Kolkata', 'Label', 'Lifestyle', 'Manoranjan', 'National',
 'Politics', 'Science', 'Spirituals', 'Sports', 'State',
 'Tech', 'Technology', 'Travel', 'World',"Cuisine","Nation"]

ARTICLES_PER_FEED = 10        # 10 x 3 feeds = 30 articles
MAX_TEXT_LENGTH   = 1500      # cap sent to Gemini
SEMANTIC_THRESHOLD = 0.70
COMET_THRESHOLD    = 0.70
MAX_WORD_COUNT = 600