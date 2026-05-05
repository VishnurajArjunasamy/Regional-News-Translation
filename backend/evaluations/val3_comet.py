from comet import download_model, load_from_checkpoint
from config import COMET_THRESHOLD

_model_path  = download_model("Unbabel/wmt22-cometkiwi-da")
_comet_model = load_from_checkpoint(_model_path)


def validate_comet(english_text: str, translated_text: str) -> dict:
    """Single-sample eval — used only if needed."""
    data   = [{"src": english_text, "mt": translated_text}]
    output = _comet_model.predict(data, batch_size=1, gpus=0, num_workers=1)
    score  = float(output.scores[0])
    return {
        "comet_score": round(score, 3),
        "passed":      score >= COMET_THRESHOLD
    }


def validate_comet_batch(records: list[dict]) -> list[dict]:
    """
    Batch eval — pass all records at once.
    Each record must have 'source_text' and 'translated' keys.
    Returns list of comet dicts aligned with input order.
    """
    data = [
        {"src": r["source_text"], "mt": r["translated"]}
        for r in records
    ]
    output = _comet_model.predict(
        data,
        batch_size=32,    # tune based on your RAM
        gpus=0,
        num_workers=1
    )
    return [
        {
            "comet_score": round(float(s), 3),
            "passed":      float(s) >= COMET_THRESHOLD
        }
        for s in output.scores
    ]