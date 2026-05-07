import os
from pipeline.state import RegTraceState
from tools.pdf_parser import parse_pdf
from tools.obligation_extractor import extract_obligations
from tools.coverage_scorer import score_coverage
from tools.rag_search import rag_search, build_index
from tools.web_search import web_search

# folder where PDFs should be placed
DATA_FOLDER = "./data"


def call_tools(state: RegTraceState) -> RegTraceState:
    print("\n[Tool Agent] Starting tool execution...")

    for task in state["task_plan"]:
        tool = task.get("tool")
        print(f"\n[Tool Agent] Running tool: {tool}")

        try:
            # ── PDF Parser ─────────────────────────────────────
            if tool == "pdf_parser":
                pdf_files = [
                    os.path.join(DATA_FOLDER, f)
                    for f in os.listdir(DATA_FOLDER)
                    if f.endswith(".pdf")
                ]
                if not pdf_files:
                    print("[Tool Agent] No PDFs found in data/ folder.")
                    state["errors"].append({"tool": "pdf_parser", "error": "No PDFs in data/ folder."})
                    continue
                for pdf_path in pdf_files:
                    chunks = parse_pdf(pdf_path)
                    state["documents"].extend(chunks)
                # index all parsed docs into ChromaDB for RAG
                if state["documents"]:
                    build_index(state["documents"])

            # ── Obligation Extractor ────────────────────────────
            elif tool == "obligation_extractor":
                if not state["documents"]:
                    print("[Tool Agent] No documents to extract from. Run pdf_parser first.")
                    state["errors"].append({"tool": "obligation_extractor", "error": "No documents available."})
                    continue
                state["obligations"] = extract_obligations(state["documents"])

            # ── Coverage Scorer ─────────────────────────────────
            elif tool == "coverage_scorer":
                if not state["obligations"]:
                    print("[Tool Agent] No obligations to score.")
                    state["errors"].append({"tool": "coverage_scorer", "error": "No obligations available."})
                    continue
                print(f"[Tool Agent] Scoring {len(state['obligations'])} obligations...")
                state["coverage_results"] = [
                    score_coverage(ob) for ob in state["obligations"]
                ]
                gaps = sum(1 for r in state["coverage_results"] if r["coverage"] == "Gap")
                partial = sum(1 for r in state["coverage_results"] if r["coverage"] == "Partially Covered")
                covered = sum(1 for r in state["coverage_results"] if r["coverage"] == "Fully Covered")
                print(f"[Tool Agent] Coverage summary — Fully Covered: {covered} | Partial: {partial} | Gap: {gaps}")

            # ── RAG Search ──────────────────────────────────────
            elif tool == "rag_search":
                results = rag_search(state["user_query"])
                for i, r in enumerate(results):
                    state["documents"].append({
                        "id": f"rag_{i}",
                        "page": 0,
                        "text": r,
                        "source": "rag_search"
                    })

            # ── Web Search ──────────────────────────────────────
            elif tool == "web_search":
                results = web_search(state["user_query"])
                for i, r in enumerate(results):
                    state["documents"].append({
                        "id": f"web_{i}",
                        "page": 0,
                        "text": r.get("content", ""),
                        "source": r.get("url", "web_search")
                    })

            else:
                print(f"[Tool Agent] Unknown tool: {tool} — skipping.")

        except Exception as e:
            err = {"tool": tool, "error": str(e)}
            state["errors"].append(err)
            print(f"[Tool Agent] ERROR in {tool}: {e}")

    print(f"\n[Tool Agent] Done. Documents: {len(state['documents'])} | "
          f"Obligations: {len(state['obligations'])} | "
          f"Coverage results: {len(state['coverage_results'])} | "
          f"Errors: {len(state['errors'])}")
    return state
