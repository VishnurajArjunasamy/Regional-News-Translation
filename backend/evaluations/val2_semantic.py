from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from config import SEMANTIC_THRESHOLD
import numpy as np

_model = SentenceTransformer("sentence-transformers/LaBSE", device="cuda:0")


def validate_semantic(english_text: str, translated_text: str) -> dict:
    embeddings = _model.encode([english_text, translated_text])
    score = float(cosine_similarity([embeddings[0]], [embeddings[1]])[0][0])
    return {
        "semantic_score": round(score, 3),
        "passed":         score >= SEMANTIC_THRESHOLD
    }


def validate_semantic_batch(records: list[dict]) -> list[dict]:
    """
    Encode all source and translated texts in two bulk encode() calls.
    """
    src_texts = [r["source_text"] for r in records]
    mt_texts  = [r["translated"]  for r in records]

    # Two encode calls instead of 500×2 individual calls
    src_embs = _model.encode(src_texts, batch_size=64,
                              show_progress_bar=True,
                              convert_to_numpy=True)
    mt_embs  = _model.encode(mt_texts,  batch_size=64,
                              show_progress_bar=True,
                              convert_to_numpy=True)

    # Vectorised cosine similarity — no loop needed
    src_norm = src_embs / np.linalg.norm(src_embs, axis=1, keepdims=True)
    mt_norm  = mt_embs  / np.linalg.norm(mt_embs,  axis=1, keepdims=True)
    scores   = (src_norm * mt_norm).sum(axis=1)   # elementwise dot = cosine sim

    return [
        {
            "semantic_score": round(float(scores[i]), 3),
            "passed":         float(scores[i]) >= SEMANTIC_THRESHOLD
        }
        for i in range(len(records))
    ]