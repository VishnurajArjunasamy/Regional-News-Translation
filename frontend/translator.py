import time
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME, MAX_WORD_COUNT

_client = genai.Client(api_key=GEMINI_API_KEY)


def truncate(text: str, max_words: int = MAX_WORD_COUNT) -> str:
    words = text.split()
    return " ".join(words[:max_words]) if len(words) > max_words else text


def translate_article(text: str, target_lang: str, max_retries: int = 10) -> str:
    truncated = text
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

    for attempt in range(max_retries):
        try:
            response = _client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
            return response.text.strip()

        except Exception as e:
            err = str(e)
            is_503 = "503" in err or "UNAVAILABLE" in err or "high demand" in err.lower()

            if is_503 and attempt < max_retries - 1:
                wait = 2 ** attempt   # 1s → 2s → 4s → 8s
                print(f"[translator] 503 on attempt {attempt + 1}, retrying in {wait}s…")
                time.sleep(wait)
                continue

            # non-503 error or retries exhausted
            return f"[Translation failed: {e}]"

    return "[Translation failed: max retries exceeded]"