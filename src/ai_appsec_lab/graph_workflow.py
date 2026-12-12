from langgraph.graph import END, START, StateGraph

from ai_appsec_lab.graph_nodes import finish, intake, safe_response
from ai_appsec_lab.graph_state import GraphState


def build_hello_graph():
    builder = StateGraph(GraphState)

    builder.add_node("intake", intake)
    builder.add_node("safe_response", safe_response)
    builder.add_node("finish", finish)

    builder.add_edge(START, "intake")
    builder.add_edge("intake", "safe_response")
    builder.add_edge("safe_response", "finish")
    builder.add_edge("finish", END)

    return builder.compile()
