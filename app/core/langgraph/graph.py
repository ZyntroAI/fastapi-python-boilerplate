"""
Graph Definition — Linear Flow with Guard First
[Input] → [Context Guard] → [LLM] → [Output] → [END]
"""
from __future__ import annotations

from langgraph.graph import END, StateGraph
from langgraph.graph.state import CompiledStateGraph

from .nodes import context_guard_node, llm_node, output_node
from .state import AgentState


def build_graph() -> CompiledStateGraph:
    """
    Build Compiled Graph — Ready to Invoke
    Flow:
    1. Context Guard ALWAYS runs FIRST (protects LLM)
    2. Then LLM receives clean/compacted messages
    3. Return formatted output
    """
    graph = StateGraph(AgentState)

    graph.add_node("context_guard", context_guard_node)
    graph.add_node("llm_generate", llm_node)
    graph.add_node("format_output", output_node)

    graph.set_entry_point("context_guard")
    graph.add_edge("context_guard", "llm_generate")
    graph.add_edge("llm_generate", "format_output")
    graph.add_edge("format_output", END)

    return graph.compile()


graph = build_graph()
