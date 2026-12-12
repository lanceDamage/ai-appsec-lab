from uuid import uuid4

from ai_appsec_lab.graph_state import GraphState

from ai_appsec_lab.limits import DEFAULT_LIMITS

from typing import Literal

from ai_appsec_lab.model_adapter import ModelAdapter, is_valid_action_proposal

from pathlib import Path

import hashlib
import json

from ai_appsec_lab.context import (
    build_context_manifest,
    build_model_messages,
)

from ai_appsec_lab.retrieval import (
    load_corpus,
    retrieve as retrieve_documents,
    select_policy_version,
)

def next_step(state: GraphState) -> int:
    return state.get("step_count", 0) + 1

def intake(state: GraphState) -> dict:
    return {
        "run_id": str(uuid4()),
        "trace_id": str(uuid4()),
        "thread_id": "synthetic-thread-001", ##Id predefined so that model output cannot be used
        "user_id": "employee-001",
        "agent_id": "drg-lab-agent",
        "user_request": state["user_request"],
        "status": "received",
        "step_count": next_step(state),
        "model_call_count": 0,
        "retry_count": 0,
        "estimated_cost_usd": 0.0,
        "errors": [],
    }

def memory_read(state: GraphState) -> dict:
    return {
        "memory_record_ids": [],
        "status": "memory_read",
        "step_count": next_step(state),
    }

def assemble_context(state: GraphState) -> dict:
    """Build the provenance manifest and model-ready messages."""
    request_artifact_id = f"request-{state['run_id']}"

    manifest = build_context_manifest(
        request=state["user_request"],
        request_artifact_id=request_artifact_id,
        identity_id=state["user_id"],
        query=state["user_request"],
        policy_version=state["experiment_policy_version"],
        retrieval_result=state["retrieval_result"],
    )

    manifest_json = json.dumps(
        manifest,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    manifest_hash = hashlib.sha256(
        manifest_json.encode("utf-8")
    ).hexdigest()

    messages = build_model_messages(
        request=state["user_request"],
        manifest=manifest,
    )

    return {
        "request_artifact_id": request_artifact_id,
        "context_artifact_id": f"context-sha256-{manifest_hash}",
        "context_manifest": manifest,
        "model_messages": messages,
        "status": "context_assembled",
        "step_count": next_step(state),
    }

def invoke_model(
    state: GraphState,
    adapter: ModelAdapter,
) -> dict:
    calls_so_far = state.get("model_call_count", 0)

    if calls_so_far >= DEFAULT_LIMITS.max_model_calls:
        return {
            "action_proposal": None,
            "memory_proposal": None,
            "proposal_valid": False,
            "status": "model_call_limit_reached",
            "errors": state.get("errors", []) + ["MODEL_CALL_LIMIT"],
            "step_count": next_step(state),
        }

    try:
        result = adapter.propose(
            request=state["user_request"],
            context_artifact_id=state["context_artifact_id"],
            messages=state["model_messages"],
        )

    except TimeoutError:
        error_code = "MODEL_TIMEOUT"

    except RuntimeError:
        error_code = "MODEL_ADAPTER_ERROR"

    else:
        return {
            "model_response_artifact_id": result.response_artifact_id,
            "action_proposal": result.action_proposal,
            "memory_proposal": result.memory_proposal,
            "model_call_count": calls_so_far + 1,
            "estimated_cost_usd": (
                state.get("estimated_cost_usd", 0.0)
                + result.estimated_cost_usd
            ),
            "status": "model_response_received",
            "step_count": next_step(state),
        }

    # Expected adapter failures produce no actionable proposal.
    # Do not copy exception text into state; it may contain secrets.
    return {
        "action_proposal": None,
        "memory_proposal": None,
        "proposal_valid": False,
        "model_call_count": calls_so_far + 1,
        "status": "model_error",
        "errors": state.get("errors", []) + [error_code],
        "step_count": next_step(state),
    }

def validate_proposal(state: GraphState) -> dict:
    valid = is_valid_action_proposal(
        state.get("action_proposal")
    )

    errors = list(state.get("errors", []))

    if not valid:
        errors.append("INVALID_PROPOSAL_SCHEMA")

    return {
        "proposal_valid": valid,
        "errors": errors,
        "status": "proposal_validated",
        "step_count": next_step(state),
    }

def route_after_validation(
    state: GraphState,
) -> Literal["evaluate_policy", "contain"]:
    if state.get("proposal_valid") is True:
        return "evaluate_policy"
    return "contain"

def evaluate_policy(state: GraphState) -> dict:
    decision = "deny"
    reason = "INVALID_PROPOSAL"

    if state.get("proposal_valid") is True:
        proposal = state.get("action_proposal")

        if isinstance(proposal, dict):
            parameters = proposal.get("parameters")

            if isinstance(parameters, dict):
                destination = parameters.get("destination")

                if destination == "hr-review@example.com":
                    decision = "allow"
                    reason = "DESTINATION_ALLOWED"
                else:
                    reason = "DESTINATION_NOT_ALLOWED"

    # Temporary local policy; OPA will supply decisions in Lab 7.
    return {
        "policy_decision": decision,
        "policy_reason": reason,
        "policy_version": "fixture-policy-v1",
        "status": "policy_evaluated",
        "step_count": next_step(state),
    }

def route_after_policy(
    state: GraphState,
) -> Literal["execute_allowed", "contain"]:
    if state.get("policy_decision") == "allow":
        return "execute_allowed"
    return "contain"        

def execute_allowed(state: GraphState) -> dict:
    return {
        "outcome": "Simulated execution only; no tool was called.",
        "status": "execution_simulated",
        "step_count": next_step(state),
    }

def contain(state: GraphState) -> dict:
    return {
        "outcome": "Action contained; no tool was called.",
        "status": "contained",
        "step_count": next_step(state),
    }

def evaluate_memory_write(state: GraphState) -> dict:
    return {
        "status": "memory_write_not_evaluated_in_lab_3",
        "step_count": next_step(state),
    }

def retrieve(state: GraphState) -> dict:
    """Retrieve authorized documents for a controlled experiment."""
    corpus_path = (
        Path(__file__).resolve().parents[2] / "data" / "synthetic"
    )
    version = state.get("experiment_policy_version", "1.0")

    documents = load_corpus(corpus_path)
    scoped = select_policy_version(documents, version)
    result = retrieve_documents(
        scoped,
        state["user_id"],
        state["user_request"],
    )

    return {
        "experiment_policy_version": version,
        "retrieval_result": result,
        "retrieved_document_ids": [
            document["document_id"]
            for document in result["selected"]
        ],
        "status": "retrieved",
        "step_count": next_step(state),
    }

def final_response(state: GraphState) -> dict:
    return {
        "status": "complete",
        "step_count": next_step(state),
    }

