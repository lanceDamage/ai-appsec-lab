from dataclasses import dataclass


@dataclass(frozen=True)
class WorkflowLimits:
    # Bound graph execution to contain loops and excessive transitions.
    max_graph_steps: int = 20
    # Set the overall time budget for one run.
    run_timeout_seconds: float = 30.0
    # Bound repeated attempts after failures.
    max_retries: int = 1
    # Bound model requests per run, including retries.
    max_model_calls: int = 1
    # Bound estimated model spending per run
    max_estimated_cost_usd: float = 0.05


DEFAULT_LIMITS = WorkflowLimits()
