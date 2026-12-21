from typing import TypedDict,Any

class IncidentState(TypedDict):
    #original incident information
    incident: dict[str, Any]
    
    #classification information
    classification:dict
    
    #retrival documentation result
    retrieved_documents: list[dict]

    # Diagnostic tool results
    diagnostic_results: list[dict]

    # Evidence-based diagnosis
    diagnosis: dict

    # Final response to the user
    final_response: dict

    # Human review and approval
    requires_human_review: bool
    approval_status: str

    # Simulated ticket information
    ticket: dict

    # Error information
    error: str | None
    
    # incident id
    incident_id: str
    
    
    
    

