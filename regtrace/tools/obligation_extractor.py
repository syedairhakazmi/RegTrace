import spacy

DEONTIC_VERBS = [
    "shall", "must", "is required", "are required",
    "must not", "may not", "is prohibited", "are prohibited",
    "should", "is obliged", "are obliged"
]

print("[Obligation Extractor] Loading spaCy model...")
try:
    _nlp = spacy.load("en_core_web_lg")
    print("[Obligation Extractor] spaCy model ready.")
except OSError:
    print("[Obligation Extractor] Model not found. Run: python -m spacy download en_core_web_lg")
    _nlp = None


def extract_obligations(chunks: list) -> list:
    """Extract sentences containing deontic verbs from text chunks."""
    if _nlp is None:
        print("[Obligation Extractor] ERROR: spaCy model not loaded.")
        return []

    print(f"\n[Obligation Extractor] Scanning {len(chunks)} chunks for obligations...")
    obligations = []

    for chunk in chunks:
        doc = _nlp(chunk["text"])
        for sent in doc.sents:
            sent_lower = sent.text.lower()
            matched_verb = next((v for v in DEONTIC_VERBS if v in sent_lower), None)
            if matched_verb:
                obligations.append({
                    "id": f"ob_{chunk['id']}_{len(obligations)}",
                    "text": sent.text.strip(),
                    "page": chunk.get("page", 0),
                    "source": chunk.get("source", ""),
                    "deontic_verb": matched_verb
                })

    print(f"[Obligation Extractor] Found {len(obligations)} obligations.")
    return obligations
