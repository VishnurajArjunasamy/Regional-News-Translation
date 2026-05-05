from transformers import pipeline
from torch.utils.data import Dataset
from config import ALL_CATEGORIES
from tqdm import tqdm

_classifier = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli",
    device="cuda:0",
    batch_size=64,
    truncation=True,
    max_length=1024,
)

_MAX_WORDS = 100


def _truncate(text: str) -> str:
    words = text.split()
    return " ".join(words[:_MAX_WORDS]) if len(words) > _MAX_WORDS else text


class TextDataset(Dataset):
    """Wraps a list of strings into a HuggingFace-compatible Dataset."""
    def __init__(self, texts: list[str]):
        self.texts = texts

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, idx):
        return self.texts[idx]


def _run_pipeline(texts: list[str], desc: str) -> list[dict]:
    dataset = TextDataset(texts)
    results = []
    for out in tqdm(
        _classifier(dataset, ALL_CATEGORIES, batch_size=64),
        total=len(dataset),
        desc=f"  [Val1] {desc}",
    ):
        results.append(out)
    return results


def get_category(text: str) -> tuple[str, float]:
    result = _classifier(_truncate(text), ALL_CATEGORIES)
    return result["labels"][0], round(result["scores"][0], 3)


def validate_category(english_text: str, translated_text: str) -> dict:
    orig_cat, orig_conf = get_category(english_text)
    pred_cat, pred_conf = get_category(translated_text)
    return {
        "original_category":    orig_cat,
        "original_confidence":  orig_conf,
        "predicted_category":   pred_cat,
        "predicted_confidence": pred_conf,
        "category_match":       orig_cat == pred_cat,
    }


def validate_category_batch(records: list[dict]) -> list[dict]:
    src_texts = [_truncate(r["source_text"]) for r in records]
    mt_texts  = [_truncate(r["translated"])  for r in records]

    src_results = _run_pipeline(src_texts, "source texts")
    mt_results  = _run_pipeline(mt_texts,  "translated texts")

    return [
        {
            "original_category":    src_results[i]["labels"][0],
            "original_confidence":  round(src_results[i]["scores"][0], 3),
            "predicted_category":   mt_results[i]["labels"][0],
            "predicted_confidence": round(mt_results[i]["scores"][0], 3),
            "category_match":       src_results[i]["labels"][0] == mt_results[i]["labels"][0],
        }
        for i in range(len(records))
    ]