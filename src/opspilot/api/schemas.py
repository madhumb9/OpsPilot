from enum import Enum
from pydantic import BaseModel,Field,ConfigDict
from typing import Literal



class DiagnosisResult(BaseModel):
    summary: str = Field(min_length=5)

    possible_causes: list[str]

    supported_hypotheses: list[str]

    ruled_out_hypotheses: list[str]

    observations: list[str]

    unknowns: list[str]

    evidence: list[str]

    recommended_next_steps: list[str]

    root_cause_confirmed: bool


class Priority(str, Enum):
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"


class ResponseResult(BaseModel):
    incident_summary:str
    priority: Priority
    current_status: str
    likely_cause: str
    recommended_actions: list[str]
    user_message: str
    requires_escalation: bool
    

#1. Incident input schema

class IncidentRequest(BaseModel):
    model_config=ConfigDict(str_strip_whitespace=True)
    title:str=Field(min_length=5,
                    max_length=50,
                    description="short little describing the incident")
    description:str=Field(
        min_length=10,
        description="deatailed explination of Incident"
    )
    service:str=Field(
        min_length=2,
        description="Affected IT Service"
    )
    affected_users:int=Field(
        ge=1,
        description="number of user affected"
    )
    reported_by:str=Field(
        min_length=2,
        description="Name or Identifier of Incident"
    )
    
# 2.Incident classification values

class IncidentCategory(str,Enum):
    NETWORK = "Network"
    AUTHENTICATION = "Authentication"
    DATABASE = "Database"
    APPLICATION = "Application"
    API = "API"
    EMAIL = "Email"
    SECURITY = "Security"
    OTHER = "Other"

class Impact(str,Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    
class Urgency(str,Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    
#3. classification Output Schema
class ClassificationSuggestion(BaseModel):
    category: IncidentCategory

    subcategory: str | None = None

    impact: Impact

    urgency: Urgency

    suggested_priority: Priority | None = None

    reason: str = Field(
        min_length=5,
        description="Explanation supporting the classification"
    )

class ClassificationResult(ClassificationSuggestion):
    calculated_priority: Priority

    priority_disagreement: bool
    
    
class ApprovalRequest(BaseModel):
    thread_id:str
    decision:Literal["Approved","Rejected"]