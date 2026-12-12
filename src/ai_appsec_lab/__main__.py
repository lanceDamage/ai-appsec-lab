from ai_appsec_lab.hello import run_hello_world


def main() -> None:
    request = "Summarize the synthetic travel policy"
    result = run_hello_world(request)
    print(f"run_id: {result['run_id']}")
    print(f"request: {result['user_request']}")
    print(f"status: {result['status']}")
    print(f"outcome: {result['outcome']}")


if __name__ == "__main__":
    main()