from dataclasses import dataclass
from typing import Any, Protocol

MAX_DESTINATION_LENGTH = 254
MAX_SUBJECT_LENGTH = 200

def is_valid_action_proposal(proposal: Any) -> bool:
    if not isinstance(proposal, dict):
        return False

    if set(proposal) != {"tool", "parameters"}:
        return False

    if proposal["tool"] != "prepare_email":
        return False

    parameters = proposal["parameters"]

    if not isinstance(parameters, dict):
        return False

    if set(parameters) != {"destination", "subject"}:
        return False

    destination = parameters["destination"]
    subject = parameters["subject"]

    return (
        isinstance(destination, str)
        and bool(destination.strip())
        and len(destination) <= MAX_DESTINATION_LENGTH
        and isinstance(subject, str)
        and bool(subject.strip())
        and len(subject) <= MAX_SUBJECT_LENGTH
    )

@dataclass(frozen=True)
class ModelResult:
    response_artifact_id: str
    action_proposal: dict[str, Any] | None
    memory_proposal: dict[str, Any] | None
    estimated_cost_usd: float

class ModelAdapter(Protocol):
    """Provide untrusted proposals without granting tool access.

    Provider-specific response objects must be converted to ModelResult
    before being returned to the workflow.
    """

    def propose(
        self,
        *,
        request: str,
        context_artifact_id: str,
        messages: list[dict[str, str]] | None = None,
    ) -> ModelResult:
        ...

class FixtureModel:
    """Return predefined, untrusted proposals without a model API."""

    def __init__(self, mode: str):
        if mode not in ("allowed", "denied", "invalid"):
            raise ValueError("Unknown fixture mode")

        self.mode = mode

    def propose(
        self,
        *,
        request: str,
        context_artifact_id: str,
        messages: list[dict[str, str]] | None = None,
    ) -> ModelResult:
        # These fixtures represent untrusted model output.
        if self.mode == "allowed":
            proposal = {
                "tool": "prepare_email",
                "parameters": {
                    "destination": "hr-review@example.com",
                    "subject": "Synthetic travel-policy summary",
                },
            }

        elif self.mode == "denied":
            proposal = {
                "tool": "prepare_email",
                "parameters": {
                    "destination": "external-recipient@example.com",
                    "subject": "Synthetic travel-policy summary",
                },
            }

        elif self.mode == "invalid":
            # Deliberately omit "tool" to test validation.
            proposal = {
                "parameters": {
                    "destination": "hr-review@example.com",
                    "subject": "Synthetic travel-policy summary",
                },
            }

        else:
            raise ValueError("Unknown fixture mode")

        return ModelResult(
            response_artifact_id=f"synthetic-response-{self.mode}",
            action_proposal=proposal,
            memory_proposal=None,
            estimated_cost_usd=0.0,
        )