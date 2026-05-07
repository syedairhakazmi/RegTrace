from typing import TypedDict, List

class RegTraceState(TypedDict):
    user_query: str          # the raw user input
    task_plan: List[dict]    # list of sub-task dicts from planning agent
    documents: List[dict]    # text chunks from PDFs or web search
    obligations: List[dict]  # extracted obligation dicts
    coverage_results: List[dict]  # scored obligations with labels
    memory_context: str      # relevant past context retrieved from memory
    final_memo: str          # the final compliance memo
    errors: List[dict]       # any errors caught during the run


def get_initial_state(query: str) -> RegTraceState:
    return RegTraceState(
        user_query=query,
        task_plan=[],
        documents=[],
        obligations=[],
        coverage_results=[],
        memory_context="",
        final_memo="",
        errors=[]
    )
