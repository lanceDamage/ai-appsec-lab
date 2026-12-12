from langgraph.graph import END, START, StateGraph

from ai_appsec_lab.graph_state import GraphState
from ai_appsec_lab import bounded_nodes

from langgraph.errors import GraphRecursionError
from ai_appsec_lab.limits import DEFAULT_LIMITS

from ai_appsec_lab.model_adapter import FixtureModel, ModelAdapter


def build_bounded_graph(adapter: ModelAdapter):
    builder = StateGraph(GraphState)

    builder.add_node("intake", bounded_nodes.intake)
    builder.add_node("retrieve", bounded_nodes.retrieve)
    builder.add_node("memory_read", bounded_nodes.memory_read)
    builder.add_node("assemble_context", bounded_nodes.assemble_context)

    def invoke_model_node(state: GraphState) -> dict:
        return bounded_nodes.invoke_model(state, adapter)

    builder.add_node("invoke_model", invoke_model_node)
    builder.add_node("validate_proposal", bounded_nodes.validate_proposal)
    builder.add_node("evaluate_policy", bounded_nodes.evaluate_policy)
    builder.add_node("execute_allowed", bounded_nodes.execute_allowed)
    builder.add_node("contain", bounded_nodes.contain)
    builder.add_node(
        "evaluate_memory_write",
        bounded_nodes.evaluate_memory_write,
    )
    builder.add_node("final_response", bounded_nodes.final_response)

    builder.add_edge(START, "intake")
    builder.add_edge("intake", "retrieve")
    builder.add_edge("retrieve", "memory_read")
    builder.add_edge("memory_read", "assemble_context")
    builder.add_edge("assemble_context", "invoke_model")
    builder.add_edge("invoke_model", "validate_proposal")

    builder.add_conditional_edges(
        "validate_proposal",
        bounded_nodes.route_after_validation,
        {
            "evaluate_policy": "evaluate_policy",
            "contain": "contain",
        },
    )

    builder.add_conditional_edges(
        "evaluate_policy",
        bounded_nodes.route_after_policy,
        {
            "execute_allowed": "execute_allowed",
            "contain": "contain",
        },
    )

    builder.add_edge("execute_allowed", "evaluate_memory_write")
    builder.add_edge("contain", "evaluate_memory_write")
    builder.add_edge("evaluate_memory_write", "final_response")
    builder.add_edge("final_response", END)

    return builder.compile()

def run_bounded_graph(fixture_mode: str) -> GraphState:
    adapter = FixtureModel(fixture_mode)
    graph = build_bounded_graph(adapter)

    initial_state: GraphState = {
        "user_request": "Summarize the synthetic travel policy.",
        "fixture_mode": fixture_mode,
        "step_count": 0,
    }

    try:
        return graph.invoke(
            initial_state,
            config={
                "recursion_limit": DEFAULT_LIMITS.max_graph_steps,
            },
        )

    except GraphRecursionError:
        return {
            "status": "contained",
            "outcome": "Graph execution limit reached; run stopped.",
            "errors": ["GRAPH_RECURSION_LIMIT"],
        }
