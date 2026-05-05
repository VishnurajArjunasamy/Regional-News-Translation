from transformers import pipeline
from config import ALL_CATEGORIES

# Swap bart-large-mnli → distilbart-mnli (3x faster, similar accuracy)
_classifier = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli",   # ← was facebook/bart-large-mnli
    device="mps",  
    batch_size=32,
)


def get_category(text: str) -> tuple[str, float]:
    result = _classifier(text, ALL_CATEGORIES)
    return result["labels"][0], round(result["scores"][0], 3)


def validate_category(english_text: str, translated_text: str) -> dict:
    orig_cat,  orig_conf  = get_category(english_text)
    pred_cat, pred_conf   = get_category(translated_text)
    return {
        "original_category":   orig_cat,
        "original_confidence": orig_conf,
        "predicted_category":  pred_cat,
        "predicted_confidence":pred_conf,
        "category_match":      orig_cat == pred_cat
    }


def validate_category_batch(records: list[dict]) -> list[dict]:
    """
    Run zero-shot on all source + translated texts in one batched pipeline call.
    """
    src_texts  = [r["source_text"] for r in records]
    mt_texts   = [r["translated"]  for r in records]

    # Batch both lists together → 2 pipeline calls total (not 500×2)
    src_results = _classifier(src_texts,  ALL_CATEGORIES, batch_size=32)
    mt_results  = _classifier(mt_texts,   ALL_CATEGORIES, batch_size=32)

    return [
        {
            "original_category":   src_results[i]["labels"][0],
            "original_confidence": round(src_results[i]["scores"][0], 3),
            "predicted_category":  mt_results[i]["labels"][0],
            "predicted_confidence":round(mt_results[i]["scores"][0], 3),
            "category_match":      src_results[i]["labels"][0] == mt_results[i]["labels"][0]
        }
        for i in range(len(records))
    ]