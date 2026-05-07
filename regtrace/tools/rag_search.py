import chromadb
import hashlib  # ← add this
from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-large-en-v1.5"
COLLECTION_NAME = "controls"
DB_PATH = "./chroma_db"

print("[RAG] Loading embedding model (first time takes ~1 min)...")
_model = SentenceTransformer(MODEL_NAME)
_client = chromadb.PersistentClient(path=DB_PATH)
_collection = _client.get_or_create_collection(COLLECTION_NAME)
print("[RAG] Embedding model ready.")


def build_index(docs: list):
    if not docs:
        print("[RAG] No documents to index.")
        return

    # ✅ Generate IDs first
    ids = [
        hashlib.md5(f"{d.get('source','')}_p{d.get('page',0)}_{d['text'][:80]}".encode()).hexdigest()
        for d in docs
    ]

    # ✅ Deduplicate — keep first occurrence of each ID
    seen = set()
    unique_docs, unique_ids = [], []
    for doc, id_ in zip(docs, ids):
        if id_ not in seen:
            seen.add(id_)
            unique_docs.append(doc)
            unique_ids.append(id_)

    print(f"[RAG] Indexing {len(unique_docs)} chunks (removed {len(docs) - len(unique_docs)} duplicates)...")

    texts = [d["text"] for d in unique_docs]
    metas = [{"source": d.get("source", ""), "page": str(d.get("page", ""))} for d in unique_docs]

    embeddings = _model.encode(texts, show_progress_bar=True).tolist()
    batch = 100
    for i in range(0, len(unique_docs), batch):
        _collection.upsert(
            documents=texts[i:i+batch],
            ids=unique_ids[i:i+batch],
            embeddings=embeddings[i:i+batch],
            metadatas=metas[i:i+batch],
        )
    print(f"[RAG] Indexed {len(unique_docs)} chunks successfully.")

def rag_search(query: str, top_k: int = 5) -> list:
    print(f"[RAG] Searching for: '{query[:60]}...'")
    if _collection.count() == 0:
        print("[RAG] Collection is empty — run build_index first.")
        return []

    q_emb = _model.encode([query]).tolist()
    results = _collection.query(query_embeddings=q_emb, n_results=min(top_k, _collection.count()))
    passages = results["documents"][0]
    print(f"[RAG] Found {len(passages)} matching passages.")
    return passages