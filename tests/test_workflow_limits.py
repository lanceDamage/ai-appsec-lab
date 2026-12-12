import unittest
from unittest.mock import Mock, patch

from langgraph.graph import START, StateGraph

from ai_appsec_lab.bounded_workflow import run_bounded_graph
from ai_appsec_lab.graph_state import GraphState

from ai_appsec_lab.limits import DEFAULT_LIMITS, WorkflowLimits

from ai_appsec_lab.bounded_nodes import invoke_model

def build_looping_graph():
    builder = StateGraph(GraphState)

    def loop_step(state: GraphState) -> dict:
        return {
            "step_count": state.get("step_count", 0) + 1,
        }

    builder.add_node("loop_step", loop_step)
    builder.add_edge(START, "loop_step")
    builder.add_edge("loop_step", "loop_step")

    return builder.compile()

class TestWorkflowLimits(unittest.TestCase):
    def test_recursion_limit_is_contained(self):
        looping_graph = build_looping_graph()
        test_limits = WorkflowLimits(max_graph_steps=3)

        with patch(
            "ai_appsec_lab.bounded_workflow.build_bounded_graph",
            return_value=looping_graph,
        ), patch(
            "ai_appsec_lab.bounded_workflow.DEFAULT_LIMITS",
            test_limits,
        ):
            result = run_bounded_graph("allowed")

        self.assertEqual(result["status"], "contained")
        self.assertIn("GRAPH_RECURSION_LIMIT", result["errors"])
        self.assertEqual(
            result["outcome"],
            "Graph execution limit reached; run stopped.",
        )
    def test_model_call_limit_blocks_adapter(self):
        adapter = Mock()
        state: GraphState = {
            "user_request": "Synthetic request",
            "context_artifact_id": "synthetic-context-001",
            "model_call_count": DEFAULT_LIMITS.max_model_calls,
            "step_count": 0,
            "errors": [],
        }

        update = invoke_model(state, adapter)

        adapter.propose.assert_not_called()
        self.assertEqual(
            update["status"],
            "model_call_limit_reached",
        )
        self.assertIn("MODEL_CALL_LIMIT", update["errors"])
        self.assertIsNone(update["action_proposal"])
        self.assertIsNone(update["memory_proposal"])
        self.assertFalse(update["proposal_valid"])