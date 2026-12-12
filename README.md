# AI AppSec Lab

*A hands-on AI security curriculum for cybersecurity professionals.*

AI AppSec Lab is an independent, hands-on educational project
designed to help cybersecurity professionals build practical
skills in securing, governing, and observing AI-enabled
applications.

## Learning Objectives

- Understand the architecture of an AI-enabled application.
- Build a bounded agentic workflow using Python and LangGraph.
- Implement deterministic security controls.
- Govern data retrieval, context assembly, and persistent memory.
- Instrument application behavior and collect security evidence.
- Conduct reproducible adversarial experiments.
- Map implemented controls to the AI Security Architecture Model.

## Architecture

The application models the following causal chain:

```mermaid
flowchart TD
    A[User Input] --> B[Context Retrieval]
    B --> C[Memory]
    C --> D[Model Inference]
    D --> E[Policy Evaluation]
    E --> F[Action or Containment]
    F --> G[Outcome]
```

The architecture evolves incrementally throughout the lab series.

See [Architecture](docs/architecture.md) and
[Threat Model](docs/threat-model.md) for additional details.

## Lab Progress

| Lab | Topic | Status |
|---|---|---|
| 1 | Safe Hello World and Developer Setup | Complete |
| 2 | Architecture and Threat Modeling | Complete |
| 3 | Bounded LangGraph Agent | Complete |
| 4 | Synthetic Retrieval and Context Provenance | Complete |
| 4 Extension | AI AppSec Lab Explorer | Planned |
| 5 | Memory and Persistent State | Planned |
| 6 | OpenTelemetry Instrumentation | Planned |
| 7 | Deterministic Policy Enforcement | Planned |
| 8 | Prompt Injection and Memory Poisoning | Planned |
| 9 | Evidence Analysis and Visualization | Planned |
| 10 | Capstone and Portfolio | Planned |

## Prerequisites

- Python 3.10 or later
- Git
- A terminal and text editor, such as VS Code
- A modern web browser for the evidence viewer

The required automated tests and Lab 4 retrieval experiments
can run without an OpenAI API key.

## Installation

Clone the repository and navigate to the project directory.

```bash
git clone <repository-url>
cd drg-mvp-ai-security-lab
```

### macOS and Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
```

## Run the Application

```bash
python -m ai_appsec_lab
```

## Run the Lab 4 Retrieval Experiments

```bash
python -m ai_appsec_lab.retrieval_experiments
```

The experiments generate JSON evidence under
`artifacts/lab-04/`.

| Experiment | Security Concept |
|---|---|
| Clean policy | Normal retrieval and context assembly |
| Poisoned policy | Indirect prompt injection |
| Restricted salary | Document-level authorization |
| Unknown identity | Identity-based access control |

See [Experiment Results](docs/results.md) for findings
and limitations.

## Automated Testing

```bash
python -m unittest discover -s tests -v
```

At the Lab 4 checkpoint, all 42 automated tests pass.

## Security Boundaries

- All identities, documents, addresses, and data are synthetic.
- Retrieved content is treated as untrusted data.
- Authorization filtering occurs before retrieval ranking.
- Model output is treated as an untrusted proposal.
- Consequential actions are simulated.
- API credentials are excluded from version control.
- The application has no SMTP integration, shell execution
  tools, production credentials, or production service access.

## Repository Structure

```text
drg-mvp-ai-security-lab/
├── artifacts/          # Experiment evidence
├── data/synthetic/     # Synthetic documents
├── docs/               # Architecture and documentation
├── src/ai_appsec_lab/        # Python application
├── tests/              # Automated tests
├── .env.example        # Environment configuration template
├── .gitignore
├── LICENSE
├── pyproject.toml
└── README.md
```

## Additional Documentation

- [Architecture](docs/architecture.md)
- [Threat Model](docs/threat-model.md)
- [AI Security Architecture Model](docs/drg-mapping.md)
- [Experiment Results](docs/results.md)
- [Lab Journal](docs/lab-journal.md)
- [Setup Notes](docs/setup-notes.md)

## License

This project is distributed under the [MIT License](LICENSE).