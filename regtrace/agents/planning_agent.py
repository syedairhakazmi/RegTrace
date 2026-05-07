import os
import json
from groq import Groq
from dotenv import load_dotenv
from pipeline.state import RegTraceState

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are a compliance planning agent for a regulatory analysis system.
The user will give you a query about regulatory compliance.
Your job is to break it into a list of sub-tasks using only these tools:
  - pdf_parser
  - web_search
  - obligation_extractor
  - rag_search
  - coverage_scorer

Return ONLY a valid JSON list. No explanation. No markdown. Just the JSON.
Example:
[
  {"task": "parse the regulatory PDF", "tool": "pdf_parser"},
  {"task": "extract obligations from parsed text", "tool": "obligation_extractor"},
  {"task": "score coverage of each obligation", "tool": "coverage_scorer"}
]
"""

def plan_task(state: RegTraceState) -> RegTraceState:
    print("\n[Planning Agent] Breaking query into tasks...")
    try:
        response = client.chat.completions.create(
            model = "llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": state["user_query"]}
            ],
            temperature=0.2,
        )
        raw = response.choices[0].message.content.strip()

        # strip markdown code fences if model adds them
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        task_plan = json.loads(raw)
        state["task_plan"] = task_plan
        print(f"[Planning Agent] {len(task_plan)} tasks planned:")
        for t in task_plan:
            print(f"  → {t['tool']}: {t['task']}")

    except Exception as e:
        state["errors"].append({"agent": "planning_agent", "error": str(e)})
        print(f"[Planning Agent] ERROR: {e}")
        # fallback plan so pipeline can still continue
        state["task_plan"] = [
            {"task": "parse the regulatory PDF", "tool": "pdf_parser"},
            {"task": "extract obligations", "tool": "obligation_extractor"},
            {"task": "score coverage", "tool": "coverage_scorer"},
        ]
        print("[Planning Agent] Using fallback task plan.")

    return state
