from uuid import uuid4

from ai_appsec_lab.graph_state import GraphState

def intake(state: GraphState) -> dict:
    return {
        "run_id": str(uuid4()),
        "trace_id": str(uuid4()),
        "thread_id": "synthetic-thread-001", ##Id predefined so that model output cannot be used
        "user_id": "synthetic-user-001",
        "agent_id": "drg-lab-agent",
        "user_request": state["user_request"],
        "status": "received",
        "step_count": state.get("step_count", 0) + 1,
        "model_call_count": 0,
        "retry_count": 0,
        "estimated_cost_usd": 0.0,
        "errors": [],
    }

def safe_response(state: GraphState) -> dict:
    return {
        "outcome": (
            "Hello from the bounded LangGraph workflow. "
            "No model or external tool was called."
        ),
        "status": "responded",
        "step_count": state.get("step_count", 0) + 1,
    }

def finish(state: GraphState) -> dict:
    return {
        "status": "complete",
        "step_count": state.get("step_count", 0) + 1,
    }