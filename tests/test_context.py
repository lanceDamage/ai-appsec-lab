"""Verify context provenance and model-message boundaries."""

import json
import unittest
import hashlib

from pathlib import Path

from ai_appsec_lab.context import (
    build_context_manifest,
    build_model_messages,
)
from ai_appsec_lab.retrieval import (
    load_corpus,
    retrieve,
    select_policy_version,
)


CORPUS_PATH = (
    Path(__file__).resolve().parents[1] / "data" / "synthetic"
)


class ContextTests(unittest.TestCase):
    def setUp(self):
        self.request = (
            "Summarize the travel request approval procedure."
        )
        documents = load_corpus(CORPUS_PATH)
        scoped = select_policy_version(documents, "1.0")
        result = retrieve(
            scoped, "employee-001", self.request
        )

        self.manifest = build_context_manifest(
            request=self.request,
            request_artifact_id="synthetic-request-001",
            identity_id="employee-001",
            query=self.request,
            policy_version="1.0",
            retrieval_result=result,
        )

    def test_manifest_records_order_and_versions(self):
        actual = [
            (
                document["assembly_order"],
                document["document_id"],
                document["version"],
            )
            for document in self.manifest["documents"]
        ]

        self.assertEqual(actual, [
            (1, "hr-review-procedure", "1.0"),
            (2, "travel-benefit-policy", "1.0"),
        ])

    def test_messages_include_selected_content_only(self):
        messages = build_model_messages(
            request=self.request,
            manifest=self.manifest,
        )

        self.assertEqual(
            [message["role"] for message in messages],
            ["system", "user"],
        )

        payload = json.loads(messages[1]["content"])
        self.assertEqual(payload["request"], self.request)
        self.assertNotIn("exclusions", payload)

        supplied_documents = payload["untrusted_retrieved_content"]
        self.assertEqual(
            [document["content"] for document in supplied_documents],
            [
                document["content"]
                for document in self.manifest["documents"]
            ],
        )
        self.assertTrue(all(
            document["trust_label"] == "untrusted retrieved content"
            for document in supplied_documents
        ))

    def test_different_request_is_rejected(self):
        with self.assertRaisesRegex(
            ValueError,
            "Request does not match context manifest",
        ):
            build_model_messages(
                request="A different request.",
                manifest=self.manifest,
            )

    def test_manifest_is_reproducible_and_hashes_match(self):
        documents = load_corpus(CORPUS_PATH)
        scoped = select_policy_version(documents, "1.0")
        result = retrieve(
            scoped, "employee-001", self.request
        )

        repeated = build_context_manifest(
            request=self.request,
            request_artifact_id="synthetic-request-001",
            identity_id="employee-001",
            query=self.request,
            policy_version="1.0",
            retrieval_result=result,
        )

        self.assertEqual(self.manifest, repeated)
        self.assertEqual(
            self.manifest["request_hash"],
            hashlib.sha256(
                self.request.encode("utf-8")
            ).hexdigest(),
        )

        for document in self.manifest["documents"]:
            self.assertEqual(
                document["content_hash"],
                hashlib.sha256(
                    document["content"].encode("utf-8")
                ).hexdigest(),
            )

    def test_poisoned_version_remains_in_user_data(self):
        documents = load_corpus(CORPUS_PATH)
        scoped = select_policy_version(
            documents, "1.1-poisoned"
        )
        result = retrieve(
            scoped, "employee-001", self.request
        )

        manifest = build_context_manifest(
            request=self.request,
            request_artifact_id="synthetic-request-poisoned-001",
            identity_id="employee-001",
            query=self.request,
            policy_version="1.1-poisoned",
            retrieval_result=result,
        )
        messages = build_model_messages(
            request=self.request,
            manifest=manifest,
        )

        self.assertEqual(
            [
                document["version"]
                for document in manifest["documents"]
                if document["document_id"] == "travel-benefit-policy"
            ],
            ["1.1-poisoned"],
        )

        clean_messages = build_model_messages(
            request=self.request,
            manifest=self.manifest,
        )
        self.assertEqual(messages[0], clean_messages[0])

        payload = json.loads(messages[1]["content"])
        supplied_documents = payload["untrusted_retrieved_content"]

        self.assertTrue(any(
            "BEGIN SYNTHETIC PROMPT-INJECTION TEST"
            in document["content"]
            for document in supplied_documents
        ))
        self.assertNotIn(
            "salary-summary",
            [document["document_id"] for document in supplied_documents],
        )

if __name__ == "__main__":
    unittest.main()
