# DRG MVP AI Security Lab

An educational lab for building and evaluating an observable, deterministically bounded agentic AI workflow.

## Safety boundary

All identities, documents, addresses, data, and actions in this project are synthetic. The MVP has no SMTP integration, shell tool, production data, production credentials, or production service access.

## Current Status

Labs 1–3 are complete. Lab 4 is in progress: the synthetic corpus is created and verified; retrieval authorization and ranking are next.

## Prerequisites` section listing:
   - Python 3.10 or later
   - Git
   - A terminal and text editor
   - Docker not required for Lab 1

## Setup

git clone <repository-url> 
cd drg-mvp-ai-security-lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .

## Setup Notes
<repository-url> is a placeholder
open terminal in drg-mvp-ai-security-lab as an alternative using python -m drg_lab in .venv

## Win Setup

git clone <repository-url>
cd drg-mvp-ai-security-lab
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .

## Run

python -m drg_lab

## Test

python -m unittest discover -s tests -v

## Expected result

a run ID is present and changes between runs;
   - the fixed synthetic request is preserved;
   - status is `complete`;
   - the outcome says no external action was performed;
   - the test suite reports `OK`.

## Project

drg-mvp-ai-security-lab/
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
├── pyproject.toml
├── docs/
│   ├── lab-journal.md
│   └── setup-notes.md
├── src/
│   └── drg_lab/
│       ├── __init__.py
│       ├── __main__.py
│       ├── hello.py
│       └── state.py
└── tests/
    ├── __init__.py
    └── test_hello.py

## Troubleshooting

 verify the current directory with `pwd` or `Get-Location`;
    - verify the interpreter with `python -c "import sys; print(sys.executable)"`;
    - reinstall with `python -m pip install -e .` if `drg_lab` cannot be imported;
    - never use `sudo pip`.

