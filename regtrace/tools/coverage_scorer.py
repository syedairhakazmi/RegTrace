from sentence_transformers import CrossEncoder
from tools.rag_search import rag_search

print("[Coverage Scorer] Loading cross-encoder model...")
_cross_encoder = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
print("[Coverage Scorer] Cross-encoder ready.")


def score_coverage(obligation: dict) -> dict:
    """Score how well internal controls cover a given obligation."""
    candidates = rag_search(obligation["text"], top_k=5)

    if not candidates:
        return {
            **obligation,
            "coverage": "Gap",
            "confidence": 0.0,
            "evidence": "No matching control documents found."
        }

    # score each candidate against the obligation
    pairs = [(obligation["text"], c) for c in candidates]
    scores = _cross_encoder.predict(pairs)

    best_idx   = int(scores.argmax())
    best_score = float(scores[best_idx])

    if best_score > 0.7:
        label = "Fully Covered"
    elif best_score > 0.3:
        label = "Partially Covered"
    else:
        label = "Gap"

    return {
        **obligation,
        "coverage":   label,
        "confidence": round(best_score, 3),
        "evidence":   candidates[best_idx]
    }
