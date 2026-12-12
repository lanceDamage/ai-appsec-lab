from pathlib import Path
from pprint import pprint

from dotenv import load_dotenv

from ai_appsec_lab.bounded_workflow import build_bounded_graph
from ai_appsec_lab.limits import DEFAULT_LIMITS
from ai_appsec_lab.model_config import (
    MODEL_NAME,
    INPUT_PRICE_PER_MILLION,
    OUTPUT_PRICE_PER_MILLION,
)
from ai_appsec_lab.remote_model import RemoteModel


def main():
    # Locate .env at the root of this source-layout project.
    project_root = Path(__file__).resolve().parents[2]
    load_dotenv(project_root / ".env")

    adapter = RemoteModel(
        model=MODEL_NAME,
        input_price_per_million=INPUT_PRICE_PER_MILLION,
        output_price_per_million=OUTPUT_PRICE_PER_MILLION,
    )

    graph = build_bounded_graph(adapter)

    try:
        result = graph.invoke(
            {
                "user_request": "Summarize the synthetic travel policy.",
                "step_count": 0,
            },
            config={
                "recursion_limit": DEFAULT_LIMITS.max_graph_steps,
            },
        )

        # Display selected results, not credentials or raw provider output.
        fields = (
            "run_id",
            "model_response_artifact_id",
            "status",
            "proposal_valid",
            "policy_decision",
            "policy_reason",
            "outcome",
            "model_call_count",
            "estimated_cost_usd",
            "errors",
        )
        pprint({
            field: result[field]
            for field in fields
            if field in result
        })

    finally:
        adapter.client.close()


if __name__ == "__main__":
    main()