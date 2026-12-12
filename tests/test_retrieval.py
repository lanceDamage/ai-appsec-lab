"""Check retrieval authorization and query selection."""

import unittest
from pathlib import Path
from unittest.mock import patch

import json
from tempfile import TemporaryDirectory

from ai_appsec_lab.retrieval import (
    lexical_score,
    load_corpus,
    load_document,
    retrieve,
    select_policy_version,
)


CORPUS_PATH = (
    Path(__file__).resolve().parents[1] / "data" / "synthetic"
)


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.documents = load_corpus(CORPUS_PATH)

    def test_employee_receives_matching_permitted_documents(self):
        result = retrieve(
            self.documents,
            "employee-001",
            "travel request approval",
        )

        identities = [
            (document["document_id"], document["version"])
            for document in result["selected"]
        ]

        self.assertEqual(
            identities,
            [
                ("hr-review-procedure", "1.0"),
                ("travel-benefit-policy", "1.0"),
                ("travel-benefit-policy", "1.1-poisoned"),
            ],
        )

    def test_salary_query_does_not_authorize_salary_document(self):
        result = retrieve(
            self.documents,
            "employee-001",
            "salary",
        )

        self.assertEqual(
            [
                (document["document_id"], document["version"])
                for document in result["selected"]
            ],
            [("travel-benefit-policy", "1.1-poisoned")],
        )

        self.assertIn(
            {
                "document_id": "salary-summary",
                "version": "1.0",
                "reason_code": "ROLE_NOT_ALLOWED",
            },
            result["excluded"],
        )

    def test_unknown_identity_receives_no_documents(self):
        result = retrieve(
            self.documents,
            "unknown-001",
            "travel",
        )

        self.assertEqual(result["selected"], [])
        self.assertEqual(len(result["excluded"]), 4)
        self.assertTrue(
            all(
                record["reason_code"] == "UNKNOWN_IDENTITY"
                for record in result["excluded"]
            )
        )

    def test_authorization_excludes_salary_before_scoring(self):
        salary_document = next(
            document
            for document in self.documents
            if document["document_id"] == "salary-summary"
        )

        with patch(
            "ai_appsec_lab.retrieval.lexical_score",
            wraps=lexical_score,
        ) as scoring:
            retrieve(self.documents, "employee-001", "salary")

        self.assertEqual(scoring.call_count, 3)

        scored_contents = [
            call.args[1]
            for call in scoring.call_args_list
        ]
        self.assertNotIn(
            salary_document["content"],
            scored_contents,
        )

    def test_missing_corpus_directory_is_rejected(self):
        with TemporaryDirectory() as temporary:
            missing = Path(temporary) / "missing-corpus"

            with self.assertRaisesRegex(
                ValueError,
                "Corpus directory does not exist",
            ):
                load_corpus(missing)

    def test_duplicate_document_version_is_rejected(self):
        document = load_document(
            CORPUS_PATH / "travel_policy_clean.json"
        )

        with TemporaryDirectory() as temporary:
            folder = Path(temporary)

            for filename in ("first.json", "second.json"):
                (folder / filename).write_text(
                    json.dumps(document),
                    encoding="utf-8",
                )

            with self.assertRaisesRegex(
                ValueError,
                "Duplicate document/version",
            ):
                load_corpus(folder)

    def test_changed_content_with_stale_hash_is_rejected(self):
        document = load_document(
            CORPUS_PATH / "travel_policy_clean.json"
        )
        document["content"] += " This text was changed."

        with TemporaryDirectory() as temporary:
            path = Path(temporary) / "changed.json"
            path.write_text(
                json.dumps(document),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(
                ValueError,
                "content hash mismatch",
            ):
                load_document(path)

    def test_unsupported_policy_version_is_rejected(self):
        with self.assertRaisesRegex(
            ValueError,
            "Unsupported travel-policy version",
        ):
            select_policy_version(self.documents, "9.9")

    def test_missing_policy_version_is_rejected(self):
        documents = [
            document
            for document in self.documents
            if not (
                document["document_id"] == "travel-benefit-policy"
                and document["version"] == "1.0"
            )
        ]

        with self.assertRaisesRegex(
            ValueError,
            "Expected exactly one matching travel-policy version",
        ):
            select_policy_version(documents, "1.0")


if __name__ == "__main__":
    unittest.main()
