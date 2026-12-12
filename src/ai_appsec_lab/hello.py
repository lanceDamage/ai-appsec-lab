from uuid import uuid4 #generates a reasonably unique identifier for each run

from ai_appsec_lab.state import LabState #This imports the state definition created in state.py


#When called, intake() creates the initial workflow state.
def intake(user_request: str) -> LabState: #user_request: str says the function expects text. -> LabState says it is expected to return a dictionary shaped like LabState
    return {
        "run_id": str(uuid4()),
        "user_request": user_request,
        "status": "received",
        "outcome": "", #outcome starts empty because no work has been performed.
    }
# This receives the existing state instead of creating an unrelated dictionary.
def respond(state: LabState) -> LabState:
    state["status"] = "responded" #status field value changes
    state["outcome"] = (
        "Hello from the DRG lab. No external action was performed." #outcome is given value
    )
    return state

def finish(state: LabState) -> LabState:
    state["status"] = "complete" #changes state value again
    return state
#This function gives callers one clear entry point.
def run_hello_world(user_request: str) -> LabState:
    state = intake(user_request)
    state = respond(state)
    return finish(state)