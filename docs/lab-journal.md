## 2026-08-21 — Lab 1, Unit 4
Goal: Record final outcomes, steps, and issues
Change: .gitignore should include .egg-info/
Verification: use unit test, start in new .venv in fresh terminal and run commands and unit tests
Evidence: no errors running any test. I did get one error when failing to type install for one command.
DRG stack layer: request:user interaction; python:application
DRG control plane: no_external_action_cap:resilience_boundary; gitignore: data control; run_id:observability
DRG risk category: low
Problem or surprise: error with syntax
Next action: 
Commit: remaining files
Knowledge-base note or concept linked:

## 2026-08-2122 — Lab 2

the Where × How × Why concept;
   - one cross-layer attack relationship;
   - the most important security claim;
   - its falsifying observation;
   - one remaining limitation.

## 2026-10-07 - Lab 3 Unit 1

Explain the difference:
   - Python function: A reusable block of code that performs a task, optionally accepting inputs and returning a result. 
   - a graph node: A connection that determines which node runs next. For example, intake → safe_response. Later, conditional edges will select a path based on state.
   - an edge: a maniputable point in a graph process
   - a compiled graph: A graph definition prepared as an executable workflow. Compilation connects and checks its structure; it does not run the workflow.
   - an invocation: One execution of the compiled graph with supplied input state.
  
Explain why graph orchestration is deterministic even though future model output will not be"
   - The function only allowed for ID creation from an application and internal function rather than an external source, including a model. 
   - Graph orchestration is deterministic because application code defines the steps, transitions, and routing rules. Future model output may vary, but the same routing rules are applied to each result. The model supplies an untrusted proposal; it does not decide which validation or enforcement steps can be skipped.
   - One nuance: deterministic orchestration doesn’t mean every value or every run is identical. Your generated IDs already vary, and future model responses may lead to different branches. The rules for selecting those branches remain defined by code.

The graph’s runtime step limit will be supplied when invoking the graph, using config={"recursion_limit": DEFAULT_LIMITS.max_graph_steps}.

## 2026-10-09 Lab 3 Unit 2 Task 3

Completed required steps while having ChatGPT explain the steps to me.
Completed Task 4

## Lab 3 Unit 2 — Verification

- Allowed fixture: validation passed; policy allowed simulated execution.
- Denied fixture: validation passed; policy denied the destination; action contained.
- Invalid fixture: validation failed; policy was skipped; action contained.
- All three workflow tests passed.
- The full test suite passed.
- No real model or external tool was called.

## 2026-10-10 Unit 3 - Model Run

- Fixture and remote adapters share the ModelAdapter interface.
- Proposal validation rejects malformed, oversized, and unexpected fields.
- Timeout and adapter-error tests reached containment without exposing the fake secret.
- All 19 automated tests passed, without live API calls.
- One live run used gpt-4.1-mini-2025-04-14, passed validation and policy, and completed simulated execution.
- Estimated cost: $0.0000944.
- Local run ID: 35c643c4-81ce-4eb4-9ac4-574f78b110af.
- Dashboard usage confirmation remains pending.

- Command and Output from first live run:
   * Command: (.venv) heathnieddu@Mac drg-mvp-ai-security-lab % python -m ai_appsec_lab.live_demo
   * Output:

      {'errors': [],
      'estimated_cost_usd': 9.44e-05,
      'model_call_count': 1,
      'outcome': 'Simulated execution only; no tool was called.',
      'policy_decision': 'allow',
      'policy_reason': 'DESTINATION_ALLOWED',
      'proposal_valid': True,
      'run_id': '35c643c4-81ce-4eb4-9ac4-574f78b110af',
      'status': 'complete'}

## 2026-10-22

Writing prompts really helped me digest today's work.
There is a lot of content and conversation that I reviewed with chat that would make for good explanation in an AI Governance for dummies volume.

## 2026-11-03 — Lab 4, Unit 1

Goal: Create a synthetic corpus for retrieval and prompt-injection experiments.
Change: Added four JSON documents with metadata and content hashes.
Verification: All four documents passed the corpus consistency checks.
Evidence: Terminal output confirmed four PASS results.
DRG stack layer: Data.
DRG control plane: Data.
DRG risk category: System Behavior (poisoning) and Data Control (unauthorized retrieval).
Problem or surprise:
Why a valid hash does not make a document trustworthy: a hash can be generated from poisoned content.
Why reading an HR procedure does not grant approval authority: in each procedure, different roles will have different permissions
Next action: Implement authorization filtering before lexical ranking.
Commit:

## 2026-11-03 - Lab 4 Unit 2

Goal: Create a test to validate corpus loading, that authorization occurs before ranking, that a deterministic lexical selection occurs, and exclusion reason codes are provided.
Change: Added one retrieval python script and a test script.
Verification: All 7 checks passed the corpus consistency checks.
Evidence: Terminal output confirmed seven PASS results.

Why must authorization happen before ranking? Because this avoids the moving unauthorized content into the processing context.
Why can the poisoned policy match “salary” while the salary summary stays excluded? Because the salary summary is restricted to a different role than the role supplied.
What does the hash-mismatch test prove—and what doesn’t it prove? It demonstrates that the loader rejects changed content when the recorded hash remains unchanged. It does not prove that content is safe or free from poisoning, and changing both the content and hash could pass validation.

## 2026-11-04 - Lab 4 Unit 3

- Unit 3 provided explicit policy-version selection, an ordered provenance manifest, model-message assembly, and a graph-to-adapter connection. Tests also check that message content counts toward size and cost limits.
- Evidence comes from local fixtures and a mocked API; no live model run was performed.
- Manifests currently reside in graph state; durable storage is still pending.
- DRG mapping: Data → Runtime → Model, with the Data control plane preserving context provenance.
Answer these reflection questions in your own words:
1. How does the manifest help reconstruct what the model received?

- The manifest records the selected documents’ exact content, IDs, versions, hashes, and assembly order, along with the request hash and retrieval query. These let us reconstruct the retrieved context assembled for the model.

2. Why doesn’t labeling content “untrusted” prevent prompt injection?

- Because that word does not enforce a deterministic control.

3. Why must document content count toward input-size and cost limits?

- Selected document content becomes part of the model input, so its size contributes to token usage and cost. Counting only the context ID would miss the document text. Excluded documents remain outside the model input.

## 2026-11-23 - Lab 4 Unit 4

Why was the poisoned policy permitted into context while the salary summary stayed excluded?

The poisoned policy was permitted into context because it passed the initial authorization checks. The following lexical retrieval check looks for positive matches but is not designed to exclude suspicious strings. For the salary summary documents, they remained excluded even though they matched the query lexicaly because those documents did not pass the initial authorization check and were never passed to scoring or selected model context.

What do the saved manifests establish, and what remains unproven?

The saved manifest record selected outcomes, where authorization must be established first. The separate scoring-call test verifies authorization happens before scoring. The manifests do not prove processing order. What remains unproven is how these tests would perform with a live model call. Also, the negative impact or control of context poisoning has not been explored.
