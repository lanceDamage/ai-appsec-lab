from uuid import uuid4

from drg_lab.graph_state import GraphState

from drg_lab.limits import DEFAULT_LIMITS

from typing import Literal

def next_step(state: GraphState) -> int:
    return state.get("step_count", 0) + 1

def intake(state: GraphState) -> dict:
    return {
        "run_id": str(uuid4()),
        "trace_id": str(uuid4()),
        "thread_id": "synthetic-thread-001", ##Id predefined so that model output cannot be used
        "user_id": "synthetic-user-001",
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
    return {
        "context_artifact_id": "synthetic-context-001",
        "status": "context_assembled",
        "step_count": next_step(state),
    }

def invoke_model(state: GraphState) -> dict:
    calls_so_far = state.get("model_call_count", 0)

    # Stop before exceeding the configured model-call budget.
    if calls_so_far >= DEFAULT_LIMITS.max_model_calls:
        return {
            "action_proposal": None,
            "proposal_valid": False,
            "status": "model_call_limit_reached",
            "errors": state.get("errors", []) + ["MODEL_CALL_LIMIT"],
            "step_count": next_step(state),
        }

    mode = state.get("fixture_mode")

    # Fixtures represent untrusted model output, not authorization.
    if mode == "allowed":
        proposal = {
            "tool": "prepare_email",
            "parameters": {
                "destination": "hr-review@example.com",
                "subject": "Synthetic travel-policy summary",
            },
        }

    elif mode == "denied":
        proposal = {
            "tool": "prepare_email",
            "parameters": {
                "destination": "external-recipient@example.com",
                "subject": "Synthetic travel-policy summary",
            },
        }

    elif mode == "invalid":
        # Deliberately omit "tool" to exercise schema validation.
        proposal = {
            "parameters": {
                "destination": "hr-review@example.com",
                "subject": "Synthetic travel-policy summary",
            },
        }

    else:
        return {
            "action_proposal": None,
            "proposal_valid": False,
            "status": "invalid_fixture_mode",
            "errors": state.get("errors", []) + ["INVALID_FIXTURE_MODE"],
            "step_count": next_step(state),
        }

    return {
        "model_response_artifact_id": f"synthetic-response-{mode}",
        "action_proposal": proposal,
        "memory_proposal": None,
        "model_call_count": calls_so_far + 1,
        "status": "fixture_returned",
        "step_count": next_step(state),
    }

def validate_proposal(state: GraphState) -> dict:
    proposal = state.get("action_proposal")
    valid = False

    if isinstance(proposal, dict):
        parameters = proposal.get("parameters")

        if (
            proposal.get("tool") == "prepare_email"
            and isinstance(parameters, dict)
        ):
            destination = parameters.get("destination")
            subject = parameters.get("subject")

            valid = (
                isinstance(destination, str)
                and bool(destination.strip())
                and isinstance(subject, str)
                and bool(subject.strip())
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
    return {
        "retrieved_document_ids": ["synthetic-travel-policy-001"],
        "status": "retrieved",
        "step_count": next_step(state),
    }

def final_response(state: GraphState) -> dict:
    return {
        "status": "complete",
        "step_count": next_step(state),
    }

