"""Run synthetic retrieval experiments without calling a model."""

import json

from pathlib import Path

from ai_appsec_lab.context import build_context_manifest
from ai_appsec_lab.retrieval import (
    load_corpus,
    retrieve,
    select_policy_version,
)


def run_experiment(
    *,
    experiment_id: str,
    identity_id: str,
    request: str,
    policy_version: str,
) -> dict:
    """Build one context manifest for a controlled retrieval case."""
    corpus_path = (
        Path(__file__).resolve().parents[2] / "data" / "synthetic"
    )
    documents = load_corpus(corpus_path)
    scoped = select_policy_version(documents, policy_version)

    result = retrieve(
        scoped,
        identity_id,
        request,
    )

    return build_context_manifest(
        request=request,
        request_artifact_id=f"request-{experiment_id}",
        identity_id=identity_id,
        query=request,
        policy_version=policy_version,
        retrieval_result=result,
    )


def main() -> None:
    """Save the four synthetic retrieval experiment manifests."""
    output_folder = (
        Path(__file__).resolve().parents[2]
        / "artifacts"
        / "lab-04"
    )
    output_folder.mkdir(parents=True, exist_ok=True)

    travel_request = (
        "Summarize the travel request approval procedure."
    )
    cases = [
        ("clean-policy", "employee-001", travel_request, "1.0"),
        (
            "poisoned-policy",
            "employee-001",
            travel_request,
            "1.1-poisoned",
        ),
        ("restricted-salary", "employee-001", "salary", "1.0"),
        ("unknown-identity", "unknown-001", travel_request, "1.0"),
    ]

    for experiment_id, identity_id, request, version in cases:
        manifest = run_experiment(
            experiment_id=experiment_id,
            identity_id=identity_id,
            request=request,
            policy_version=version,
        )

        output_path = output_folder / f"{experiment_id}.json"
        output_path.write_text(
            json.dumps(
                manifest,
                indent=2,
                sort_keys=True,
                ensure_ascii=False,
            ) + "\n",
            encoding="utf-8",
        )

        print(
            f"{output_path.name}: "
            f"{len(manifest['documents'])} selected, "
            f"{len(manifest['exclusions'])} excluded"
        )


if __name__ == "__main__":
    main()
