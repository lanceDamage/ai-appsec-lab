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

## verification notes
manually ran test and unit test scripts from fresh terminal after deactivating .venv and then restarting it