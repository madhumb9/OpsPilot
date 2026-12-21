from opspilot.graph.state import IncidentState
from opspilot.agents.supervisor import supervisor

def route_supervisor(state:IncidentState):
    
    #ask the supervisor to decide next step
    decision=supervisor(state)
    
    #Return the destination for langgraph
    if decision == "human_review":
        return "human_review"
    if decision == "investigate":
        return "investigate"
    
    raise ValueError(f"unknown supervisor decision:{decision}")

def route_approval(state:IncidentState):
    
    approval_status=state["approval_status"]
    
    if approval_status == "Approved":
        return "Approved"
    if approval_status == "Rejected":
        return "Rejected"
    
    raise ValueError(
        f"Invalid approval status:{approval_status}"
    )
    
def route_after_diagnostics(state:IncidentState):
    if state["error"] is not None:
        return "failed"
    return "continue"


    
    