import pytest
from pydantic import ValidationError

from opspilot.api.schemas import (IncidentRequest,
                                  Impact,
                                  Urgency,
                                  Priority,
                                  ClassificationSuggestion)

def test_valid_incidentrequest():
    Incident=IncidentRequest(
        title="VPN connection failure",
        description="Employees cannot connect to the company VPN.",
        service="Corporate VPN",
        affected_users=25,
        reported_by="Support Team",
    )
    assert Incident.title == "VPN connection failure"
    assert Incident.affected_users==25
    
def test_invalid_short_title():
    with pytest.raises(ValidationError):
        IncidentRequest(
        title="VPN",
        description="Employees cannot connect to the company VPN.",
        service="Corporate VPN",
        affected_users=25,
        reported_by="Support Team",
        )
        
def test_invalid_affected_users():
    with pytest.raises(ValidationError):
        IncidentRequest(
        title="VPN connection failure",
        description="Employees cannot connect to the company VPN.",
        service="Corporate VPN",
        affected_users=0,
        reported_by="Support Team",
        )
        
def test_valid_classification_suggestions():
    result=ClassificationSuggestion(
        category="Network",
        subcategory="VPN connectivity",
        impact=Impact.HIGH,
        urgency=Urgency.HIGH,
        suggested_priority=Priority.P1,
        reason="Multiple employees cannot access internal services.",
    
    )
    assert result.category.value == "Network"
    assert result.suggested_priority == Priority.P1