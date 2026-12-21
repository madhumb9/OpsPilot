from fastapi import APIRouter,HTTPException
from uuid import uuid4

from opspilot.api.schemas import IncidentRequest,ApprovalRequest
from opspilot.database.repository import (save_incident,get_incident_report,
                                          get_ticket,get_all_tickets,get_all_incidents)
from opspilot.graph.workflow import app_graph
from langgraph.types import Command


router=APIRouter()

@router.post("/incidents")
def create_incident(incident:IncidentRequest):
    
    thread_id=str(uuid4())
    initial_state = {
        "incident": incident.model_dump(),
        "classification": {},
        "retrieved_documents": [],
        "diagnostic_results": [],
        "diagnosis": {},
        "final_response": {},
        "requires_human_review": False,
        "approval_status": "Pending",
        "ticket": {},
        "incident_id": "",
        "error": None,
    }
    config={
        "configurable":{
            "thread_id":thread_id
        }
    }
    
    
    try:
       result=app_graph.invoke(initial_state,config=config)
       return {
            "message": "Incident workflow started",
            "incident_id": result.get("incident_id"),
            "thread_id": thread_id,
            "status": (
                "awaiting_approval"
                if result.get("__interrupt__")
                else "workflow_completed"
            ),
            "classification": result.get("classification"),
            "diagnosis": result.get("diagnosis"),
            "final_response": result.get("final_response"),
       }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )
        
@router.post("/approvals/{incident_id}")
def process_approval(incident_id:str,approval:ApprovalRequest):
    
    config={
        "configurable":{
            "thread_id":approval.thread_id
        }
    }
    
    try:
        # Retrieve the paused workflow state
        snapshot=app_graph.get_state(config)
        if not snapshot.values:
            raise HTTPException(
                status_code=404,
                detail="workflow not found"
            )
        # Verify that this workflow belongs to the incident
        if snapshot.values.get("incident_id") !=incident_id:
            raise HTTPException(
                status_code=404,
                detail="Incident does not match this workflow"
            )
        if snapshot.values.get("approval_status")!="Pending":
            raise HTTPException(
                status_code=404,
                detail="This incident is not awaiting approval"
            )
        result=app_graph.invoke(
            Command(resume=approval.decision),
            config=config
        )
        return {
            "message": "Approval processed successfully",
            "incident_id": incident_id,
            "approval_status": result.get("approval_status"),
            "ticket": result.get("ticket"),
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc)
        )
        
@router.get("/incidents/{incident_id}/report")
def incident_report(incident_id:str):
    report=get_incident_report(incident_id)
    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )
    return report

@router.get("/tickets/{ticket_id}")
def get_ticket_details(ticket_id:str):
    ticket=get_ticket(ticket_id)
    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )
        
    return {
        "ticket_id":ticket.ticket_id,
        "incident_id":ticket.incident_id,
        "priority":ticket.priority,
        "status":ticket.status,
        "simulated":ticket.simulated,
        "created_at":ticket.created_at,
    }
    
@router.get("/tickets")
def list_tickets():
    tickets=get_all_tickets()
    return [
        {
            "ticket_id":ticket.ticket_id,
            "incident_id":ticket.incident_id,
            "priority":ticket.priority,
            "status":ticket.status,
            "simulated":ticket.simulated,
            "created_at":ticket.created_at,
        }
        for ticket in tickets
    ]
    
@router.get("/incidents")
def list_incidents():
    incidents=get_all_incidents()
    return [
        {
            "incident_id": incident.id,
            "title": incident.title,
            "description": incident.description,
            "service": incident.service,
            "affected_users": incident.affected_users,
            "reported_by": incident.reported_by,
            "category": incident.category,
            "impact": incident.impact,
            "urgency": incident.urgency,
            "priority": incident.priority,
            "created_at": incident.created_at,
        }
        for incident in incidents
    ]

    