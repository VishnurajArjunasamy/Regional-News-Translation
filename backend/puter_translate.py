import os
import requests
from openai import OpenAI
from dotenv import load_dotenv
from config import MODEL_NAME, MAX_TEXT_LENGTH,MAX_WORD_COUNT


load_dotenv()


# ── Auth: exchange username/password for token ────────────────
def _get_puter_token() -> str:
    """Login with username/password and return auth token."""
    resp = requests.post(
        "https://api.puter.com/login",
        json={
            "username": os.getenv("PUTER_USERNAME"),
            "password": os.getenv("PUTER_PASSWORD"),
        },
        headers={"Content-Type": "application/json"},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()["token"]


_token  = _get_puter_token()
_client = OpenAI(
    base_url="https://api.puter.com/puterai/openai/v1/",
    api_key=_token,
)

MODEL_NAME = MODEL_NAME


# ── Helpers ───────────────────────────────────────────────────
def truncate(text: str, max_words: int = MAX_WORD_COUNT) -> str:
    words = text.split()
    return " ".join(words[:max_words]) if len(words) > max_words else text


# ── Main translation function ─────────────────────────────────
def translate_article(text: str, target_lang: str) -> str:
    truncated = text   # or truncate(text) if you want word cap

    prompt = f"""You are a professional news translator for an Indian regional newspaper.

Task: Translate the English news article below into {target_lang}.

Rules:
- Output ONLY the translated text. No preamble, no explanations, no comments.
- Do NOT include phrases like "Here is the translation" or "{target_lang} translation:".
- Do NOT use markdown formatting, bold text, or headers.
- Preserve all proper nouns (names of people, places, organizations) as-is.
- Maintain journalistic tone — formal, neutral, third-person.
- Translate idioms naturally into {target_lang} equivalents, not word-for-word.
- Keep paragraph structure identical to the original.

English article:
{truncated}

{target_lang} translation:"""

    try:
        response = _client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"[Translation failed: {e}]"