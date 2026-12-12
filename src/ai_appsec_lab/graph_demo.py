from ai_appsec_lab.graph_workflow import build_hello_graph


def main() -> None:
    graph = build_hello_graph()
    result = graph.invoke(
        {"user_request": "Summarize the synthetic travel policy"},
        config={"recursion_limit": 10},
    )

    print(f"run_id: {result['run_id']}")
    print(f"trace_id: {result['trace_id']}")
    print(f"status: {result['status']}")
    print(f"steps: {result['step_count']}")
    print(f"outcome: {result['outcome']}")


if __name__ == "__main__":
    main()
    