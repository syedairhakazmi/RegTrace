from langgraph.graph import StateGraph, END
from pipeline.state import RegTraceState
from agents.memory_agent import retrieve_memory, save_memory
from agents.planning_agent import plan_task
from agents.tool_agent import call_tools
from agents.execution_agent import generate_memo


def build_graph():
    graph = StateGraph(RegTraceState)

    graph.add_node("retrieve_memory", retrieve_memory)
    graph.add_node("plan",            plan_task)
    graph.add_node("call_tools",      call_tools)
    graph.add_node("generate_memo",   generate_memo)
    graph.add_node("save_memory",     save_memory)

    graph.add_edge("retrieve_memory", "plan")
    graph.add_edge("plan",            "call_tools")
    graph.add_edge("call_tools",      "generate_memo")
    graph.add_edge("generate_memo",   "save_memory")
    graph.add_edge("save_memory",     END)

    graph.set_entry_point("retrieve_memory")
    return graph.compile()


app = build_graph()
