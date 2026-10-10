# Workstation Setup Notes 08172026

OSVersion: MacOS Tahoe 26.5.2
chipMem: Apple M3, 8 GB RAM
pythonVersion: Python 3.14.2
gitVersion: 2.50.1 (Apple Git-155)
dockerVersion: command not found
testEditor: vsCode

## Docker availability

- VS Code Docker-related extension: installed or detected
- `docker --version`: failed with `zsh: command not found`
- Docker Desktop application: present / not found / not yet checked
- Lab conclusion: Docker is not currently available from the terminal
- Action: defer installation or repair until the OPA lab

## pip and python versions

pip 25.3 from /Users/heathnieddu/Documents/Projects/drg-mvp-ai-security-lab/.venv/lib/python3.14/site-packages/pip (python 3.14)

## Secret testing
Secret-ignore verification must be completed immediately after Git initialization in Unit 2

## git
git was initiated and no remote github connection was established.
commit identifier was beb1625

## hello world and unit test
python functions defined and scripts compiled to return hello world
unique uuids created
unit test created and tested
the requests maps to the DRG User Interaction layer, 
the three functions map to the Application layer, 
the generated `run_id` maps to the foundation of the Observability plane.

## Verification notes

- Manually ran the application and unit tests from a fresh terminal after deactivating and reactivating `.venv`.
- I was initially confused when `git status --short` displayed uncommitted files. I learned that Git reports unstaged and untracked files separately from committed files.
- Added `*.egg-info/` and `.venv-check/` to `.gitignore`.

## 2026-08-22 — Lab 2 progress

Completed the Lab 2 architecture, threat-model, and DRG-mapping documents.

Created local commit `1463aac` with the message `Map DRG architecture and risks`.

Next step: complete the Lab 2 journal entry and acceptance-test review before beginning Lab 3.

## Working on Lab 3, Task 1

Received error message when importing LangGraph:

(.venv) heathnieddu@Mac drg-mvp-ai-security-lab % python -c "import langgraph; print('LangGraph import succeeded')"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import langgraph; print('LangGraph import succeeded')
    ^^^^^^^^^^^^^^^^
ModuleNotFoundError: No module named 'langgraph'

Resolved: skipped over install

Successful import.

## 2026-10-07 - Lab 3 Progress

Task 1: Conducted initial checks to verify installation. 
  Used this installation command: python -m pip install langgraph
Task 2: Verified version and pinned it in .toml as Version 1.2.11
Task 3 and 4: Set up graph nodes, workflow, state, and tests.
Unit 2 is complete and Unit 3 is next.

## 2026-10-10 - Lab 3 Unit Three

Installation notes:
Command: python -m pip install openai python-dotenv

Dependency Versions:
  langgraph==1.2.11
  openai==3.28.0
  python-dotenv==1.2.4
