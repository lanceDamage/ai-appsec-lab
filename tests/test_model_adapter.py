import unittest

from ai_appsec_lab.model_adapter import (
    FixtureModel,
    MAX_DESTINATION_LENGTH,
    MAX_SUBJECT_LENGTH,
    is_valid_action_proposal,
)


class TestActionProposalValidation(unittest.TestCase):
    def make_valid_proposal(self):
        return FixtureModel("allowed").propose(
            request="Synthetic request",
            context_artifact_id="synthetic-context-001",
        ).action_proposal

    def test_allowed_and_denied_fixtures_have_valid_structure(self):
        for mode in ("allowed", "denied"):
            with self.subTest(mode=mode):
                result = FixtureModel(mode).propose(
                    request="Synthetic request",
                    context_artifact_id="synthetic-context-001",
                )
                self.assertTrue(
                    is_valid_action_proposal(result.action_proposal)
                )

    def test_missing_required_field_is_rejected(self):
        proposal = self.make_valid_proposal()
        del proposal["tool"]

        self.assertFalse(is_valid_action_proposal(proposal))

    def test_wrong_type_and_blank_values_are_rejected(self):
        for field in ("destination", "subject"):
            for value in (None, 42, [], "", "   "):
                with self.subTest(field=field, value=value):
                    proposal = self.make_valid_proposal()
                    proposal["parameters"][field] = value

                    self.assertFalse(
                        is_valid_action_proposal(proposal)
                    )

    def test_text_length_boundaries(self):
        limits = {
            "destination": MAX_DESTINATION_LENGTH,
            "subject": MAX_SUBJECT_LENGTH,
        }

        for field, limit in limits.items():
            for length, expected in (
                (limit, True),
                (limit + 1, False),
            ):
                with self.subTest(field=field, length=length):
                    proposal = self.make_valid_proposal()
                    proposal["parameters"][field] = "x" * length

                    self.assertEqual(
                        is_valid_action_proposal(proposal),
                        expected,
                    )

    def test_unexpected_fields_are_rejected(self):
        fields = (
            "user_id",
            "approval",
            "classification",
            "risk",
            "policy_version",
            "extra",
        )

        for field in fields:
            for location in ("proposal", "parameters"):
                with self.subTest(field=field, location=location):
                    proposal = self.make_valid_proposal()
                    target = (
                        proposal
                        if location == "proposal"
                        else proposal["parameters"]
                    )
                    target[field] = "untrusted-claim"

                    self.assertFalse(
                        is_valid_action_proposal(proposal)
                    )