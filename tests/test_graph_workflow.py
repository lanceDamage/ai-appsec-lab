import unittest

from ai_appsec_lab.graph_workflow import build_hello_graph


class HelloGraphTests(unittest.TestCase):
    def test_model_free_graph_completes(self) -> None:
        graph = build_hello_graph()

        result = graph.invoke(
            {"user_request": "Summarize the synthetic travel policy"},
            config={"recursion_limit": 10},
        )

        self.assertTrue(result["run_id"])
        self.assertTrue(result["trace_id"])
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["step_count"], 3)
        self.assertEqual(result["model_call_count"], 0)
        self.assertIn("No model or external tool was called", result["outcome"])


if __name__ == "__main__":
    unittest.main()
    