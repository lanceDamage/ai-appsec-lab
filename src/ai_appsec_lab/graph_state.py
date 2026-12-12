from typing import Any, TypedDict

from ai_appsec_lab.retrieval import RetrievalResult


class GraphState(TypedDict, total=False):
    run_id: str
    trace_id: str
    thread_id: str
    user_id: str
    agent_id: str

    user_request: str
    request_artifact_id: str
    retrieved_document_ids: list[str]
    memory_record_ids: list[str]
    context_artifact_id: str

    experiment_policy_version: str
    retrieval_result: RetrievalResult
    context_manifest: dict[str, Any]
    model_messages: list[dict[str, str]]

    model_response_artifact_id: str
    action_proposal: dict[str, Any] | None
    memory_proposal: dict[str, Any] | None

    fixture_mode: str

    proposal_valid: bool
    policy_decision: str
    policy_reason: str
    policy_version: str

    outcome: str
    status: str
    step_count: int
    model_call_count: int
    retry_count: int
    estimated_cost_usd: float
    errors: list[str]   