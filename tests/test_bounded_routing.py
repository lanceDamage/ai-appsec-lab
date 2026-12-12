import unittest

from ai_appsec_lab.bounded_nodes import (
    route_after_policy,
    route_after_validation,
)


class TestBoundedRouting(unittest.TestCase):
    def test_valid_proposal_routes_to_policy(self):
        state = {"proposal_valid": True}

        self.assertEqual(
            route_after_validation(state),
            "evaluate_policy",
        )

    def test_invalid_or_missing_validation_routes_to_containment(self):
        for state in [
            {"proposal_valid": False},
            {},
            {"proposal_valid": "true"},
        ]:
            with self.subTest(state=state):
                self.assertEqual(
                    route_after_validation(state),
                    "contain",
                )

    def test_explicit_allow_routes_to_execution(self):
        state = {"policy_decision": "allow"}

        self.assertEqual(
            route_after_policy(state),
            "execute_allowed",
        )

    def test_other_decisions_route_to_containment(self):
        for state in [
            {"policy_decision": "deny"},
            {},
            {"policy_decision": "unknown"},
            {"policy_decision": None},
        ]:
            with self.subTest(state=state):
                self.assertEqual(
                    route_after_policy(state),
                    "contain",
                )