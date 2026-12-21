from pathlib import Path
from uuid import uuid4

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker

from opspilot.database.models import Base,Incident,Diagnosis,Approval,Ticket

#store the database in the project root

PROJECT_ROOT=Path(__file__).resolve().parents[3]
DB_PATH=PROJECT_ROOT/"opspilot.db"

engine=create_engine(f"sqlite:///{DB_PATH}",
                     connect_args={"check_same_thread":False},)

SessionLocal=sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
    ticket_columns = {
        column["name"] for column in inspect(engine).get_columns(Ticket.__tablename__)
    }
    if "created_at" not in ticket_columns:
        with engine.begin() as connection:
            connection.execute(
                text("ALTER TABLE tickets ADD COLUMN created_at DATETIME")
            )
            connection.execute(
                text(
                    """
                    UPDATE tickets
                    SET created_at = COALESCE(
                        (
                            SELECT approved_at
                            FROM approvals
                            WHERE approvals.incident_id = tickets.incident_id
                            ORDER BY approvals.id DESC
                            LIMIT 1
                        ),
                        (
                            SELECT created_at
                            FROM incidents
                            WHERE incidents.id = tickets.incident_id
                        )
                    )
                    WHERE created_at IS NULL
                    """
                )
            )
    
def save_incident(incident:dict):
    incident_id=f"INC-{uuid4().hex[:8].upper()}"
    
    with SessionLocal() as session:
        record = Incident(
            id=incident_id,
            title=incident["title"],
            description=incident["description"],
            service=incident["service"],
            affected_users=incident["affected_users"],
            reported_by=incident["reported_by"],
        )
        session.add(record)
        session.commit()
    return incident_id

def get_incident(incident_id:str):
    with SessionLocal() as session:
        return session.get(Incident,incident_id)
    
    
def save_classification(incident_id:str,classification:dict):
    with SessionLocal() as session:
        incident=session.get(Incident,incident_id)
        
        if incident is None:
            raise ValueError("incident not found.")
        
        incident.category=classification["category"]
        incident.impact=classification["impact"]
        incident.urgency=classification["urgency"]
        incident.priority=classification["calculated_priority"]
        session.commit()
        
def save_diagnosis(incident_id:str,diagnosis:dict):
    with SessionLocal() as session:
        record=Diagnosis(
            incident_id=incident_id,
            diagnosis_data=diagnosis,
            root_cause_confirmed=diagnosis["root_cause_confirmed"],
            
        )
        session.add(record)
        session.commit()
        
def save_approval(incident_id:str,decision:str):
    with SessionLocal() as session:
        record=Approval(
            incident_id=incident_id,
            decision=decision,
        )
        session.add(record)
        session.commit()
        
def save_ticket(incident_id:str,ticket_data:dict):
    with SessionLocal() as session:
        record=Ticket(
            ticket_id=ticket_data["ticket_id"],
            incident_id=incident_id,
            priority=ticket_data["priority"],
            status=ticket_data["status"],
            simulated=ticket_data["simulated"],
            
        )
        session.add(record)
        session.commit()

def get_incident_report(incident_id:str):
    with SessionLocal() as session:
        incident=session.get(Incident,incident_id)
        
        if incident is None:
            return None
        diagnosis=session.query(Diagnosis).filter(
            Diagnosis.incident_id==incident_id
        ).first()
        approval=session.query(Approval).filter(
            Approval.incident_id==incident_id
        ).order_by(Approval.id.desc()).first()
        ticket=session.query(Ticket).filter(
            Ticket.incident_id==incident_id
        ).first()
        return {
            "incident_id": incident.id,
            "title": incident.title,
            "description": incident.description,
            "service": incident.service,
            "affected_users": incident.affected_users,
            "category": incident.category,
            "priority": incident.priority,
            "diagnosis": (
                diagnosis.diagnosis_data if diagnosis else {}
            ),
            "approval_status": (
                approval.decision if approval else "Pending"
            ),
            "ticket": {
                "ticket_id": ticket.ticket_id,
                "priority": ticket.priority,
                "status": ticket.status,
                "simulated": ticket.simulated,
                "created_at": ticket.created_at,
            } if ticket else {},
        }
        
def get_ticket(ticket_id:str):
    with SessionLocal() as session:
        return session.get(Ticket,ticket_id)
    
def get_all_tickets():
    with SessionLocal() as session:
        return session.query(Ticket).order_by(Ticket.created_at.desc()).all()
    
def get_all_incidents():
    session=SessionLocal()
    
    try:
        incidents=(
            session.query(Incident).order_by(Incident.created_at.desc()).all()
        )
        return incidents
    finally:
        session.close()
        
    

        
