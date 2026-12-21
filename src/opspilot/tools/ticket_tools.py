from uuid import uuid4


def create_simulated_ticket(
    incident:str,
    classification:dict,
    approval_status:str
):
    #never create a ticket without human approval
    if approval_status != "Approved":
        raise ValueError("Ticket creation requires human approval.")
    
    ticket={
        "ticket_id":f"TKT-{uuid4().hex[:8].upper()}",
        "title":incident["title"],
        "description":incident["description"],
        "service":incident["service"],
        "category":classification["category"],
        "priority":classification["calculated_priority"],
        "status":"Open",
        "created_by":"OpsPilot",
        "simulated":True,
    }
    
    return ticket
    