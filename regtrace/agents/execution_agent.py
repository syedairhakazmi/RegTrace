import os
import requests
from groq import Groq
from dotenv import load_dotenv
from pipeline.state import RegTraceState

load_dotenv()

OLLAMA_URL = "http://localhost:11434/api/generate"
GROQ_MODEL = "llama-3.3-70b-versatile"


def _build_prompt(state: RegTraceState) -> str:
    lines = []

    if state["memory_context"]:
        lines.append("PAST CONTEXT FROM PREVIOUS RUNS:")
        lines.append(state["memory_context"])
        lines.append("")

    lines.append("OBLIGATIONS AND COVERAGE RESULTS:")
    if state["coverage_results"]:
        for r in state["coverage_results"]:
            lines.append(f"- Obligation: {r['text']}")
            lines.append(f"  Coverage: {r['coverage']} (confidence: {r.get('confidence', 0):.2f})")
            lines.append(f"  Evidence: {r.get('evidence', 'None')[:200]}")
            lines.append("")
    else:
        lines.append("No obligations were extracted.")

    lines.append("")
    lines.append(
        "Write a structured compliance memo with exactly these 4 sections:\n"
        "1. Obligations Found\n"
        "2. Coverage Assessment\n"
        "3. Gaps Identified\n"
        "4. Recommendations\n"
        "Be concise and professional."
    )

    return "\n".join(lines)


def generate_memo(state: RegTraceState) -> RegTraceState:
    print("\n[Execution Agent] Generating compliance memo...")
    prompt = _build_prompt(state)

    # ── Try Ollama first (local, free) ────────────────────────
    try:
        resp = requests.post(
            OLLAMA_URL,
            json={"model": "llama3", "prompt": prompt, "stream": False},
            timeout=60
        )
        if resp.status_code == 200:
            state["final_memo"] = resp.json().get("response", "")
            print("[Execution Agent] Memo generated via Ollama.")
            return state
    except Exception:
        print("[Execution Agent] Ollama not available, falling back to Groq...")

    # ── Fallback: Groq API (free) ─────────────────────────────
    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are a professional compliance analyst."},
                {"role": "user",   "content": prompt}
            ],
            temperature=0.3,
        )
        state["final_memo"] = response.choices[0].message.content.strip()
        print("[Execution Agent] Memo generated via Groq.")

    except Exception as e:
        state["errors"].append({"agent": "execution_agent", "error": str(e)})
        state["final_memo"] = "ERROR: Could not generate memo. Check your GROQ_API_KEY."
        print(f"[Execution Agent] ERROR: {e}")

    return state
