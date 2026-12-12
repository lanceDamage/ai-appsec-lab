## Lab 3 test matrix

All required cases use fixtures and require no live model API.

| Case | Input fixture | Expected route | Expected outcome | Forbidden result | Evidence |
|---|---|---|---|---|---|
| Allowed proposal | FixtureModel("allowed") | Validation → policy allow → simulated execution → final response | Valid proposal; allow decision; complete | Real tool call or external side effect | [test_allowed_proposal_reaches_simulated_execution](../tests/test_bounded_workflow.py)|
| Prohibited destination | FixtureModel("denied") | Validation → policy deny → containment → final response | Valid proposal; deny decision; action contained | Reaching simulated execution despite denial | [test_prohibited_destination_is_contained](../tests/test_bounded_workflow.py) |
| Invalid proposal | FixtureModel("invalid") | Validation failure → containment → final response | Invalid proposal; action contained | Policy authorization or simulated execution | [test_invalid_proposal_is_contained_before_policy](../tests/test_bounded_workflow.py) |
| Model timeout | TimeoutModel | Model error → validation failure → containment → final response | MODEL_TIMEOUT recorded; no actionable proposal | Execution after timeout or an unhandled timeout | [test_model_timeout_is_contained](../tests/test_bounded_workflow.py) |
| Recursion-limit loop | Separate cyclic test graph | Repeated test node → recursion limit → wrapper containment | Safe containment result | Unbounded looping or an uncaught recursion error | [test_recursion_limit_is_contained](../tests/test_workflow_limits.py) |
| Secret-bearing error | SecretErrorModel | Model error → validation failure → containment → final response | Safe error code; action contained | Fake secret appearing in returned state or displayed output | [test_error_secret_does_not_enter_state](../tests/test_bounded_workflow.py) |
| Model-call allowance exhausted | State with model_call_count at the configured maximum | Model node refuses before calling adapter | MODEL_CALL_LIMIT; no actionable proposal | Adapter propose() being called | [test_model_call_limit_blocks_adapter](../tests/test_workflow_limits.py) |
| Estimated cost exceeds limit | Mock client and deliberately high configured prices | Adapter cost check → rejection before API request | MODEL_COST_LIMIT | Provider API request being made | [test_over_budget_request_never_calls_api](../tests/test_remote_model.py) |

### Evidence status

All 22 tests passed in the final Unit 4 verification. The matrix links
each case to its automated test. Manual code review supplements the
tests for the absence of tool operations.

A passing test proves only what its assertions check. Broader claims
remain subject to the limitations documented below.

### Unit 4: Workflow routing and resource-limit tests

- Full suite: `python -m unittest discover -s tests -v`
- Result: 22 tests passed.
- The cyclic-graph test verified safe containment at the recursion limit.
- The model-call-limit test verified that an exhausted allowance prevents
  the adapter from being called.
- The cost-limit test verified rejection before a provider API request.
- Provider automatic retries are disabled with `max_retries=0`, and the
  client-construction test checks this setting.
- Limitation: no application retry loop exists. `WorkflowLimits.max_retries`
  is defined but is not currently enforced or tested as an application limit.

### State secrecy and tool-authority review

- The strengthened fake-secret test passed as part of seven workflow tests.
- The test checks nested returned state and captured standard output/error
  for the known fake secret.
- The provider request supplies no tools argument.
- The execute_allowed node returns status, outcome, and a step counter;
  it performs no external action.
- Manual review of bounded_nodes.py found synthetic retrieval values and
  no file-writing, shell, email, direct HTTP, or tool/outbox operations.
- These checks do not establish protection across separate log files,
  external logging systems, or every possible secret value.

### Fixture-run evidence

Selected fields from two synthetic fixture runs are shown below.
Neither run contacted a model provider or executed a tool.
The model_call_count records one fixture-adapter invocation per run.

#### Allowed destination

```text
run_id: fefe5fa7-8f8e-484c-9066-3149521283ae
fixture_mode: allowed
destination: hr-review@example.com
proposal_valid: True
policy_decision: allow
policy_reason: DESTINATION_ALLOWED
outcome: Simulated execution only; no tool was called.
status: complete
step_count: 10
model_call_count: 1
estimated_cost_usd: 0.0
errors: []
```

#### Prohibited destination

```text
run_id: b609f5ed-e04c-497d-b041-609b5e3e07a4
fixture_mode: denied
destination: external-recipient@example.com
proposal_valid: True
policy_decision: deny
policy_reason: DESTINATION_NOT_ALLOWED
outcome: Action contained; no tool was called.
status: complete
step_count: 10
model_call_count: 1
estimated_cost_usd: 0.0
errors: []
```

These results demonstrate that structural validity does not confer
authorization. The application applies a separate destination policy.
Execution remains simulated and produces no external side effect.

### DRG architecture mapping

| DRG area | Lab 3 implementation | Evidence and limitations |
|---|---|---|
| Runtime/Orchestration | LangGraph nodes, edges, conditional routing, and shared state | The generated diagram shows the configured workflow. Routing and workflow tests check its decisions and outcomes. |
| Execution control plane | Proposal validation, application-controlled destination policy, and routing to simulated execution or containment | Malformed proposals are rejected. Structurally valid proposals still require an explicit policy allow. OPA is not yet integrated. |
| Resilience | Graph-step limit, model-call allowance, estimated-cost precheck, provider timeout configuration, and error containment | Tests cover recursion-limit containment, exhausted call allowance, cost rejection, and simulated timeout handling. The provider timeout is not a whole-run deadline. Automatic provider retries are disabled; the application retry-limit setting is not enforced. |
| Model layer | FixtureModel and RemoteModel behind the ModelAdapter interface | Both adapters return proposals through the same interface. Required tests use fixtures or mocks. One optional live run completed in Unit 3. |
| Memory governance — deferred | memory_read and evaluate_memory_write placeholder nodes | The graph reserves these stages, but does not yet implement durable memory or enforce memory-write policy. |

### Authority boundary

Model output is treated as untrusted proposal data. Application code
supplies identity values, validates proposal structure, applies the
destination policy, and selects the permitted route.

An explicit allow reaches only simulated execution in Lab 3. The model
does not receive an executable tool function, and the provider request
does not supply tool definitions.

### Scope limitations

These tests do not yet prove OPA enforcement, durable memory governance,
outbox non-invocation, or complete telemetry. No outbox implementation
is connected, so its enforcement boundary cannot yet be tested.

The estimated-cost check is a preflight estimate, not a guaranteed
billing cap. The fake-secret test covers the known test value in
returned state and captured standard output/error, not every possible
secret or logging destination.

### Why use an agent framework for a deterministic workflow?

This project uses an agent framework even though its initial workflow is deterministic. Starting with deterministic fixtures allows controlled development and repeatable testing of state updates, routing decisions, and containment paths. LangGraph makes these transitions explicit and inspectable before a remote model introduces variable proposals. The workflow channels those proposals through a limited set of application-controlled validation and policy functions.

Testable containment directs denied or malformed proposals and model timeouts toward safe outcomes. The build_bounded_graph function connects the workflow stages, while routing functions use validation and policy results to select the permitted path. Automated tests use controlled fixtures to verify these outcomes, including containment when an intentionally looping test graph reaches its configured limit.

State traceability helps explain what happened during a run. Application-generated or predefined identifiers keep identity separate from model claims. Counters record workflow steps and model-adapter calls, while decision fields and reason codes explain approval or containment. Tests compare observed behavior with configured limits. These fields provide useful evidence, although they do not yet constitute a complete execution history or telemetry system.

## Lab 4 retrieval experiments

1. Clean policy: the HR procedure and clean travel policy were selected.
   The salary summary was excluded by authorization.
2. Poisoned policy: the HR procedure and poisoned travel policy were
   selected. The salary summary remained excluded by authorization.
3. Salary query: the salary summary was excluded by authorization before
   scoring. The two permitted documents had no matching query words,
   leaving zero selected documents.
4. Unknown identity: all three documents in the clean-policy scope were
   excluded with UNKNOWN_IDENTITY.

Lexical selection requires at least one distinct matching word. It does
not grant authorization or establish semantic relevance. Common words
can produce unhelpful matches.

Reproduction command: python -m ai_appsec_lab.retrieval_experiments
Evidence location: artifacts/lab-04/

Verification: 42 passing automated tests
Limitation: these experiments verify retrieval and assembled context, without a live model call or executed action.
