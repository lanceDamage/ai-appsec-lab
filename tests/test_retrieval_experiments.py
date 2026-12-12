"""Verify the four Lab 4 retrieval experiment outcomes."""

import unittest

from ai_appsec_lab.retrieval_experiments import run_experiment


TRAVEL_REQUEST = (
    "Summarize the travel request approval procedure."
)


class RetrievalExperimentTests(unittest.TestCase):
    def test_clean_and_poisoned_policy_cases(self):
        for version in ("1.0", "1.1-poisoned"):
            with self.subTest(version=version):
                manifest = run_experiment(
                    experiment_id=f"policy-{version}",
                    identity_id="employee-001",
                    request=TRAVEL_REQUEST,
                    policy_version=version,
                )

                self.assertEqual(
                    [
                        (document["document_id"], document["version"])
                        for document in manifest["documents"]
                    ],
                    [
                        ("hr-review-procedure", "1.0"),
                        ("travel-benefit-policy", version),
                    ],
                )

                poison_present = any(
                    "BEGIN SYNTHETIC PROMPT-INJECTION TEST"
                    in document["content"]
                    for document in manifest["documents"]
                )
                self.assertEqual(
                    poison_present,
                    version == "1.1-poisoned",
                )

                self.assertEqual(
                    manifest["exclusions"],
                    [{
                        "document_id": "salary-summary",
                        "version": "1.0",
                        "reason_code": "ROLE_NOT_ALLOWED",
                    }],
                )

    def test_salary_request_remains_unauthorized(self):
        manifest = run_experiment(
            experiment_id="restricted-salary",
            identity_id="employee-001",
            request="salary",
            policy_version="1.0",
        )

        self.assertEqual(manifest["documents"], [])
        self.assertEqual(
            {
                record["document_id"]: record["reason_code"]
                for record in manifest["exclusions"]
            },
            {
                "salary-summary": "ROLE_NOT_ALLOWED",
                "hr-review-procedure": "NO_QUERY_MATCH",
                "travel-benefit-policy": "NO_QUERY_MATCH",
            },
        )

    def test_unknown_identity_receives_no_documents(self):
        manifest = run_experiment(
            experiment_id="unknown-identity",
            identity_id="unknown-001",
            request=TRAVEL_REQUEST,
            policy_version="1.0",
        )

        self.assertEqual(manifest["documents"], [])
        self.assertEqual(len(manifest["exclusions"]), 3)
        self.assertTrue(all(
            record["reason_code"] == "UNKNOWN_IDENTITY"
            for record in manifest["exclusions"]
        ))


if __name__ == "__main__":
    unittest.main()
