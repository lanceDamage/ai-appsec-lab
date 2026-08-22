from typing import TypedDict


class LabState(TypedDict): #Describes the expected shape of a Python dictionary.
    run_id: str
    user_request: str
    status: str
    outcome: str