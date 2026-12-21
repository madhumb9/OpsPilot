from opspilot.graph.state import IncidentState

def supervisor(state: IncidentState) -> str:
    if state.get("requires_human_review", False):
        return "human_review"

    if not state.get("classification"):
        raise ValueError("incident classification is missing")

    return "investigate"