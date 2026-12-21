from datetime import datetime,timezone

from sqlalchemy import(
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)

from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column

class Base(DeclarativeBase):
    pass

class Incident(Base):
    __tablename__="incidents"
    
    id:Mapped[str]=mapped_column(String,primary_key=True)
    title:Mapped[str]=mapped_column(String(150))
    description:Mapped[str]=mapped_column(Text)
    service:Mapped[str]=mapped_column(String(100))
    affected_users:Mapped[int]=mapped_column(Integer)
    reported_by:Mapped[str]=mapped_column(String(100))
    
    category:Mapped[str | None]=mapped_column(String(150),nullable=True)
    impact:Mapped[ str | None]=mapped_column(String(20),nullable=True)
    urgency: Mapped[str | None] = mapped_column(String(20), nullable=True)
    priority: Mapped[str | None] = mapped_column(String(10), nullable=True)
    
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),
                                              default=lambda:datetime.now(timezone.utc),)
    
class Diagnosis(Base):
    __tablename__="diagnosis"
    
    id:Mapped[str]=mapped_column(Integer,primary_key=True,autoincrement=True)
    incident_id:Mapped[str]=mapped_column(ForeignKey("incidents.id"),unique=True,)
    diagnosis_data:Mapped[dict]=mapped_column(JSON)
    root_cause_confirmed:Mapped[bool]=mapped_column(Boolean,default=False)
    
class Ticket(Base):
    __tablename__="tickets"
    
    ticket_id:Mapped[str]=mapped_column(String,primary_key=True)
    incident_id:Mapped[str]=mapped_column(ForeignKey("incidents.id"))
    priority:Mapped[str]=mapped_column(String(10))
    status:Mapped[str]=mapped_column(String(20),default="Open")
    simulated:Mapped[bool]=mapped_column(Boolean,default=False)
    created_at:Mapped[datetime]=mapped_column(
        DateTime(timezone=True),
        default=lambda:datetime.now(timezone.utc),
    )
    
class Approval(Base):
    __tablename__="approvals"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    incident_id: Mapped[str] = mapped_column(ForeignKey("incidents.id"))
    decision: Mapped[str] = mapped_column(String(20))
    approved_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),
                                               default=lambda:datetime.now(timezone.utc),)
    
    
    
    
    
    