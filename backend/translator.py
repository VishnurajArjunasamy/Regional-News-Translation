from google import genai
from config import GEMINI_API_KEY, MODEL_NAME, MAX_TEXT_LENGTH,MAX_WORD_COUNT

_client = genai.Client(api_key=GEMINI_API_KEY)


def truncate(text: str, max_words: int = MAX_WORD_COUNT) -> str:
    words = text.split()
    return " ".join(words[:max_words]) if len(words) > max_words else text


def translate_article(text: str, target_lang: str) -> str:
    # truncated = truncate(text)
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

    try:
        response = _client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        return response.text.strip()
    except Exception as e:
        return f"[Translation failed: {e}]"