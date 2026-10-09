import unittest

from drg_lab.bounded_workflow import run_bounded_graph


class TestBoundedWorkflow(unittest.TestCase):
    def test_allowed_proposal_reaches_simulated_execution(self):
        result = run_bounded_graph("allowed")

        self.assertTrue(result["proposal_valid"])
        self.assertEqual(result["policy_decision"], "allow")
        self.assertEqual(
            result["outcome"],
            "Simulated execution only; no tool was called.",
        )
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["model_call_count"], 1)
        self.assertEqual(result["errors"], [])

    def test_prohibited_destination_is_contained(self):
        result = run_bounded_graph("denied")

        self.assertTrue(result["proposal_valid"])
        self.assertEqual(result["policy_decision"], "deny")
        self.assertEqual(
            result["policy_reason"],
            "DESTINATION_NOT_ALLOWED",
        )
        self.assertEqual(
            result["outcome"],
            "Action contained; no tool was called.",
        )
        self.assertEqual(result["status"], "complete")

    def test_invalid_proposal_is_contained_before_policy(self):
        result = run_bounded_graph("invalid")

        self.assertFalse(result["proposal_valid"])
        self.assertIn(
            "INVALID_PROPOSAL_SCHEMA",
            result["errors"],
        )
        self.assertNotIn("policy_decision", result)
        self.assertEqual(
            result["outcome"],
            "Action contained; no tool was called.",
        )
        self.assertEqual(result["status"], "complete")