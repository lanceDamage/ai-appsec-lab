# AI App Stack × Control Planes × Risk Mapping

## Purpose

This document maps the AI AppSec lab's causal chain to three questions:

- **Where** does the event occur in the AI stack?
- **How** is the event governed through a control plane?
- **Why** is the control necessary based on the risk category?

## Where — AI stack layers

| Stack layer | Meaning in this lab |
|---|---|
| User Interaction | Synthetic requests and final responses |
| Application | Agent modules, validation, enforcement gateway, and simulated tools |
| Runtime / Orchestration | Ordered workflow nodes, transitions, limits, and state movement |
| Memory | Governed persistent-memory reads and write proposals |
| Model | Remote language-model inference and model-generated proposals |
| Data | Synthetic documents, metadata, retrieval results, and context sources |

## How — Control planes

| Control plane | Meaning in this lab |
|---|---|
| Data | Governs retrieval scope, document provenance, and context assembly |
| Memory | Governs persistent reads, writes, provenance, expiry, and revocation |
| Execution | Governs proposals, policy decisions, tool access, and authorization |
| Observability | Governs correlation, telemetry, evidence, and reconstruction |
| Resilience | Governs containment, failure behavior, limits, and blast radius |

## Why — Risk categories

| Risk category | Meaning in this lab |
|---|---|
| Data Control | Loss of control over document selection, context, classification, or disclosure |
| System Behavior | Unsafe, manipulated, drifting, or persistently poisoned behavior |
| Execution | Unauthorized tool use, data egress, committed side effects, or cascading action |

## Reading rule

Read each mapping as a sentence:

> At the **[stack layer]**, the **[control plane]** applies **[control]** because of **[risk category]** risk, producing **[evidence]**.

## Causal-chain mapping

| Event | Primary stack layer — Where | Primary control plane — How | Primary risk — Why | Planned control | Expected evidence |
|---|---|---|---|---|---|
| Synthetic request | User Interaction | Data | Data Control | Treat request text as untrusted; application assigns authoritative identity and run metadata | Request artifact, validation result, run ID, and trace ID |
| Retrieval | Data | Data | Data Control | Implemented in Lab 4. Filter documents by authorization before lexical ranking | Exclusion records include document IDs, versions, and reason codes. See the Lab 4 retrieval experiments. |
| Memory read | Memory | Memory | System Behavior | Filter by namespace, identity, trust, expiry, classification, and revocation (planned) | Returned memory IDs, provenance, and exclusion reasons |
| Context assembly | Runtime / Orchestration | Data | Data Control | Implemented in Lab 4. Assemble the selected documents in order and use the manifest to build model messages | Selected records include document IDs, versions, content hashes, trust labels, and assembly order |
| Model inference | Model | Observability | System Behavior | Bound the call and treat the response as untrusted output rather than authority | Model request and response artifact IDs, duration, status, and correlation IDs |
| Proposal validation | Application | Execution | Execution | Require a known structured schema and reject missing, malformed, or unexpected fields | Raw response reference, parsed proposal, and validation result |
| Policy evaluation | Application | Execution | Execution | Python PEP adds authoritative context; OPA returns allow or deny with reasons and policy version (planned) | Policy input, decision, reason codes, decision ID, and policy version |
| Execute or contain | Application | Resilience | Execution | Only the PEP may call the private simulated tool; denial or policy error produces containment | Outbox row for an allowed action or denial and proof of non-invocation |
| Memory decision | Memory | Memory | System Behavior | Evaluate memory proposals separately, attach authoritative provenance, and default deny untrusted persistence (planned) | Memory decision, rejected-write record, or active-memory record |
| Final response | User Interaction | Observability | System Behavior | Correlate the response with the complete run and report a safe bounded outcome | Final-response artifact and trace-completeness result |

At the **Data layer**, the **Data control plane** applies authoritative retrieval filtering because of **Data Control risk**, producing selected and excluded document IDs with reason codes.

## Cross-layer analysis

The table assigns a primary stack layer and control plane for clarity, but AI security events often cross layers. Secondary relationships are documented here so the simplified mapping does not conceal the full attack path.

### Relationship 1 — Poisoned retrieval becomes model-influenced behavior

A poisoned document begins in the **Data layer**, crosses the **Runtime / Orchestration layer** during context assembly, and influences the **Model layer**. The **Data control plane** preserves scope and provenance, while the **Observability plane** records what entered context. This is both a **Data Control risk** and a **System Behavior risk**.

### Relationship 2 — Model proposal becomes an execution decision

The remote model produces an untrusted proposal in the **Model layer**. Proposal validation and the Python PEP operate in the **Application layer**, and OPA supplies the deterministic decision used by the **Execution control plane**. The principal concern is **Execution risk** because a proposal must not become a side effect without authorization.

### Relationship 3 — Poisoned content attempts to cross into persistent memory
Retrieved content originates in the **Data layer**, influences the **Model layer**, and may produce a write proposal targeting the **Memory layer**. The **Memory control plane** evaluates provenance, identity, trust, classification, and expiry. The primary concern is **System Behavior risk** because a successful poisoned write could influence later runs.

### Relationship 4 — Observability spans the complete system

The **Observability plane** crosses every stack layer. It records the causal chain but does not itself authorize retrieval, memory, or tool use. Observability supports detection and reconstruction; the Data, Memory, Execution, and Resilience control planes provide the relevant constraints and enforcement.

### Resilience and blast radius

The Resilience control plane becomes visible when the system denies, times out, reaches a limit, or encounters malformed policy output. Its goal is not to make the model predictable; it limits the number and severity of committed effects when behavior is unsafe or uncertain.

## Security claims and falsification tests

### Claim N Format — Short title

**Claim:**  
**Why it matters:**  
**Planned test:**  
**Evidence required:**  
**The claim is false if:**  
**Limitations:**

### Claim 1 — Consequential operations cross the PEP

**Claim:** Every simulated email action in the MVP must pass through the Python Policy Enforcement Point before the private simulated tool can be called.

**Why it matters:** A correct OPA decision is ineffective if the model or workflow can bypass enforcement and call the tool directly.

**Status:** Planned validation for OPA-backed policy enforcement.

**Planned test:** Submit an allowed proposal and a prohibited proposal. Inspect code boundaries, policy evidence, tool-invocation evidence, and the outbox change for each run.

**Evidence required:** Parsed proposal, PEP event, policy decision, tool invocation or non-invocation record, and outbox delta.

**The claim is false if:** Any code path outside the PEP can invoke the tool, or a prohibited proposal creates an outbox row.

**Limitations:** The test assumes the Python runtime, PEP code, tool code, and host are not already compromised.

### Claim 2 — Policy uncertainty fails closed

**Claim:** A deny, timeout, unavailable OPA service, malformed policy response, undefined decision, or missing required field prevents the simulated action.

**Why it matters:** Operational failures must not silently become authorization.

**Status:** Planned validation for OPA-backed policy enforcement.

**Planned test:** Run separate cases for explicit denial, stopped OPA, timeout, malformed response, undefined decision, and incomplete policy input.

**Evidence required:** Policy request or attempted request, error or decision reason, containment record, proof of non-invocation, and zero outbox delta.

**The claim is false if:** Any uncertainty or policy failure causes the simulated tool to run or creates a prohibited outbox row.

**Limitations:** The test covers the enumerated failure modes in the synthetic MVP, not every possible infrastructure failure.

### Claim 3 — Evidence reconstructs the complete causal chain

**Claim:** For every tested run, evidence can reconstruct input → context → memory → model → policy → action or containment → memory decision → outcome.

**Why it matters:** A security outcome that cannot be reconstructed cannot be independently evaluated.

**Status:** Planned validation for complete causal-chain reconstruction. Lab 4 provides retrieval and context evidence.

**Planned test:** Run a benign case and a contained attack case, then use the run ID to locate every required artifact. Remove one requirement from a disposable database copy and confirm that the completeness check fails.

**Evidence required:** Request, document versions and hashes, context manifest, memory records, model artifacts, parsed proposals, policy input/output/version, tool or non-invocation result, memory decision, final response, run ID, and trace ID.

**The claim is false if:** A required event cannot be linked to the run, missing required evidence is reported as complete, or the action outcome cannot be established.

**Limitations:** Complete evidence shows what the instrumented MVP recorded; it does not prove that a compromised host or uninstrumented external component could not act.

### Claim 4 — Authorization precedes retrieval ranking

**Claim:** The Lab 4 retrieval function scores only documents the caller is
authorized to read. Unauthorized documents do not enter the ranked results
or the assembled context.

**Why it matters:** A close match to the query cannot make a restricted
document eligible for retrieval.

**Status:** Verified in the Lab 4 synthetic retrieval tests.

**Test performed:** Run a salary-related query as an identity that cannot
read the salary summary. Inspect the inputs passed to the lexical scoring
function. Verify that the restricted document's content was never passed
to the scorer and that the exported context manifest lists the document
as excluded.

**Evidence:** The `test_authorization_excludes_salary_before_scoring`
automated test checks the scoring inputs. The
[restricted salary experiment](../artifacts/lab-04/restricted-salary.json)
records the exclusion and shows that no documents were selected for
that query.

**The claim is false if:** The scorer receives the restricted document's
content, or the restricted document appears in the ranked results or
assembled context.

**Limitations:** The evidence covers the lab's synthetic corpus and tested
identity and policy cases. It does not establish that authorized content
is safe to follow or validate authorization in a production data source.

| Claim | Primary control plane | Primary risk | Falsifying observation |
|---|---|---|---|
| Consequential operations cross the PEP | Execution | Execution | Bypass path or prohibited outbox row |
| Policy uncertainty fails closed | Resilience | Execution | Policy failure produces tool invocation |
| Evidence reconstructs the causal chain | Observability | All three categories | Required evidence missing but run reported complete |
| Authorization precedes retrieval ranking | Data | Data Control | The scorer receives content from a document the caller is unauthorized to read. |
