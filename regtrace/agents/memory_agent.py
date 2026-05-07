import os
from datetime import datetime
import chromadb
from sentence_transformers import SentenceTransformer
from pipeline.state import RegTraceState

DB_PATH = "./memory_db"
COLLECTION_NAME = "memory"
MODEL_NAME = "BAAI/bge-large-en-v1.5"

print("[Memory Agent] Loading embedding model...")
_model = SentenceTransformer(MODEL_NAME)
_client = chromadb.PersistentClient(path=DB_PATH)
_collection = _client.get_or_create_collection(COLLECTION_NAME)
print("[Memory Agent] Ready.")


def retrieve_memory(state: RegTraceState) -> RegTraceState:
    print("\n[Memory Agent] Checking memory for past runs...")
    try:
        if _collection.count() == 0:
            print("[Memory Agent] No past runs in memory yet.")
            state["memory_context"] = ""
            return state

        q_emb = _model.encode([state["user_query"]]).tolist()
        results = _collection.query(query_embeddings=q_emb, n_results=min(3, _collection.count()))

        docs = results["documents"][0]
        metas = results["metadatas"][0]

        context_parts = []
        for i, (doc, meta) in enumerate(zip(docs, metas)):
            context_parts.append(
                f"Past run {i+1} [{meta.get('timestamp', '')}]:\n"
                f"Query: {meta.get('query', '')}\n"
                f"Summary: {doc[:300]}"
            )

        state["memory_context"] = "\n\n".join(context_parts)
        print(f"[Memory Agent] Retrieved {len(docs)} past runs from memory.")

    except Exception as e:
        print(f"[Memory Agent] Retrieve error: {e}")
        state["memory_context"] = ""

    return state


def save_memory(state: RegTraceState) -> RegTraceState:
    print("\n[Memory Agent] Saving this run to memory...")
    try:
        summary = state["final_memo"][:400] if state["final_memo"] else "No memo generated."
        run_id = f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        emb = _model.encode([state["user_query"]]).tolist()
        _collection.upsert(
            ids=[run_id],
            documents=[summary],
            embeddings=emb,
            metadatas=[{
                "timestamp": datetime.now().isoformat(),
                "query": state["user_query"],
                "obligations_found": str(len(state["obligations"])),
                "gaps": str(sum(1 for r in state["coverage_results"] if r.get("coverage") == "Gap"))
            }]
        )
        print(f"[Memory Agent] Saved run as '{run_id}'.")

    except Exception as e:
        print(f"[Memory Agent] Save error: {e}")

    return state
