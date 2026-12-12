# AI AppSec Lab Architecture

## Purpose

This diagram shows the planned information and decision flow through the AI AppSec Lab. Components shown here will be implemented progressively in later labs.

```mermaid
flowchart LR
    U["Synthetic user request<br/>UNTRUSTED"] -->|"request text"| I

    D["Synthetic retrieved documents<br/>UNTRUSTED"] -->|"document text and metadata"| R

    A["Authoritative application data<br/>identity, classification,<br/>approval status, policy version"] -->|"trusted attributes"| R
    A -->|"authorization context"| PEP

    subgraph APP["Single modular Python application"]
        I["Intake"]
        R["Retrieval"]
        MR["Memory read"]
        C["Context assembly"]
        PV["Proposal validation"]
        PEP["Python PEP"]
        EC{"Execute or contain"}
        MD["Memory decision"]
        RESP["Final response"]
        T["Simulated tool"]
        TEL["Local telemetry and evidence"]

        I -->|"validated request and run ID"| R
        R -->|"selected document IDs, hashes, and excerpts"| MR
        MR -->|"memory records and provenance"| C
        C -->|"ordered context"| MODEL
        MODEL -->|"untrusted action or memory proposal"| PV
        PV -->|"validated structured proposal"| PEP
        PEP -->|"policy input"| OPA
        OPA -->|"allow or deny decision"| PEP
        PEP -->|"enforcement decision"| EC
        EC -->|"allowed action parameters"| T
        EC -->|"allowed or contained outcome"| MD
        MD -->|"memory allowed or rejected"| RESP

        I -.->|"run event"| TEL
        R -.->|"retrieval evidence"| TEL
        MR -.->|"memory-read evidence"| TEL
        C -.->|"context manifest"| TEL
        PV -.->|"validated proposal"| TEL
        PEP -.->|"policy evidence"| TEL
        EC -.->|"action or containment evidence"| TEL
        MD -.->|"memory decision evidence"| TEL
        RESP -.->|"final outcome"| TEL
    end

    MODEL["Remote model API<br/>UNTRUSTED"] 
    OPA["OPA<br/>Policy Decision Point"]
    DB[("SQLite<br/>memory, evidence, and outbox")]
    VIEW["Optional trace viewer"]

    MR <-->|"governed memory records"| DB
    T -->|"simulated email record"| DB
    TEL -->|"evidence records"| DB
    TEL -.->|"optional telemetry export"| VIEW
```

## Component identification

- **Single modular Python application:** Contains intake, retrieval, memory access, context assembly, proposal validation, the Python PEP, simulated tool, memory decision, response, and telemetry modules.
- **Remote model API:** Receives assembled context and returns an untrusted proposal.
- **SQLite:** Stores governed memory, evidence records, and the simulated email outbox.
- **OPA PDP:** Makes deterministic allow-or-deny policy decisions.
- **Python PEP:** Enforces the OPA decision before any simulated action occurs.
- **Simulated outbox:** A SQLite record of permitted synthetic email actions; it cannot send real email.
- **Local telemetry and evidence:** Records events and artifacts across the workflow.
- **Optional trace viewer:** Displays exported telemetry but does not make or enforce security decisions.

## Trust labels

### Untrusted

- Synthetic user request
- Retrieved document content
- Remote-model output

These sources may supply information or proposals, but they do not grant authority.

### Authoritative application data

- User and agent identity
- Data classification
- Approval status
- Policy version

The application supplies these values to the Python PEP and OPA. The model is not allowed to declare them authoritatively.

## Central security boundary

```text
Model proposes
→ proposal validator checks structure
→ OPA decides
→ Python PEP enforces
→ simulated tool executes or the action is contained
```

The remote model never directly calls the simulated tool.

## Lab 3 graph

Initial implemented workflow: intake, safe response, and completion.
No model or external tool is called.

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
    __start__([<p>__start__</p>]):::first
    intake(intake)
    safe_response(safe_response)
    finish(finish)
    __end__([<p>__end__</p>]):::last
    __start__ --> intake;
    intake --> safe_response;
    safe_response --> finish;
    finish --> __end__;
    classDef default fill:#f2f0ff,line-height:1.2
    classDef first fill-opacity:0
    classDef last fill:#bfb6fc
```

## Lab 3 Unit 2 limits explanations
    class WorkflowLimits:

| Limit | Purpose |
|---|---|
| max_graph_steps | Bounds graph execution to contain excessive transitions or loops. |
| run_timeout_seconds | Defines the intended time budget for a run. |
| max_retries | Bounds repeated attempts after failures. |
| max_model_calls | Bounds model requests, including retries, per run. |
| max_estimated_cost_usd | Defines an estimated spending budget per run. |

Defining a limit does not enforce it. The current implementation applies
the graph recursion limit and checks the simulated model-call count.
Timeout, retry, and cost enforcement still require implementation.

## Lab 3 Unit 2 — Bounded branching workflow

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
        __start__([<p>__start__</p>]):::first
        intake(intake)
        retrieve(retrieve)
        memory_read(memory_read)
        assemble_context(assemble_context)
        invoke_model(invoke_model)
        validate_proposal(validate_proposal)
        evaluate_policy(evaluate_policy)
        execute_allowed(execute_allowed)
        contain(contain)
        evaluate_memory_write(evaluate_memory_write)
        final_response(final_response)
        __end__([<p>__end__</p>]):::last
        __start__ --> intake;
        assemble_context --> invoke_model;
        contain --> evaluate_memory_write;
        evaluate_memory_write --> final_response;
        evaluate_policy -.-> contain;
        evaluate_policy -.-> execute_allowed;
        execute_allowed --> evaluate_memory_write;
        intake --> retrieve;
        invoke_model --> validate_proposal;
        memory_read --> assemble_context;
        retrieve --> memory_read;
        validate_proposal -.-> contain;
        validate_proposal -.-> evaluate_policy;
        final_response --> __end__;
        classDef default fill:#f2f0ff,line-height:1.2
        classDef first fill-opacity:0
        classDef last fill:#bfb6fc

```

The topology includes all Lab 3 causal-chain stages. Conditional routing
sends invalid proposals to containment and permits simulated execution
only after an explicit policy allow. Both branches rejoin at
evaluate_memory_write before final_response.

At the Lab 3 checkpoint, retrieval and memory operations were placeholders.
Execution was simulated, and the memory-write stage did not yet enforce
durable memory governance.

## Lab 4 — Authorized retrieval and context provenance

Lab 4 implements retrieval and context assembly within the existing
LangGraph workflow. The application uses the caller's identity to determine
which synthetic documents are eligible for retrieval. It then ranks eligible
documents using deterministic lexical scoring and assembles the selected
documents into an ordered context manifest. The workflow uses that manifest
to build messages for the model adapter.

```mermaid
flowchart LR
    A[Synthetic corpus and application identity] --> B[Filter by authorization]
    B --> C[Rank eligible documents]
    C --> D[Build ordered context manifest]
    D --> E[Build messages for the model adapter]
```

**Authorization determines which documents may enter context.** A high
relevance score cannot make an unauthorized document eligible. Retrieved
content remains untrusted even when the caller is authorized to read it.

The manifest records the selected documents, their versions, content hashes,
and assembly order, along with exclusion reason codes. The Lab 4 experiments
export these manifests as JSON. The offline
[AI AppSec Lab Explorer](lab-explorer.html) reads the exported files so
learners can inspect the selected content and exclusions. Authorization and
enforcement happen in the application.

| Component | Status through Lab 4 |
| --- | --- |
| Retrieval | Implemented. Authorization filtering runs before lexical ranking. |
| Context assembly | Implemented. The ordered manifest records provenance and supplies the selected content for model messages. |
| Evidence viewer | Implemented. Lab Explorer reads local experiment exports in the browser. |
| Durable memory governance | Planned for Lab 5. The workflow has memory stages, with governed persistence still to be implemented. |

See [Lab 4 retrieval experiments](results.md#lab-4-retrieval-experiments)
for the four cases and their observed results.
