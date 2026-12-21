import pytest

from opspilot.graph.nodes import create_simulated_ticket

def test_ticket_created_for_approval():
    incident={
        "title": "VPN connection failure",
        "description": "Employees cannot connect to the company VPN.",
        "service": "Corporate VPN",
    }
    classification={
        "category": "Network",
        "calculated_priority": "P2",
    }
    ticket=create_simulated_ticket(
        incident=incident,
        classification=classification,
        approval_status="Approved"
    )
    assert ticket["ticket_id"].startswith("TKT-")
    assert ticket["status"]=="Open"
    assert ticket["priority"] == "P2"
    assert ticket["simulated"] is True
    
def test_ticket_not_created_without_approval():
    incident={
        "title": "VPN connection failure",
        "description": "Employees cannot connect to the company VPN.",
        "service": "Corporate VPN",
    }
    classification={
        "category": "Network",
        "calculated_priority": "P2",
    }
    with pytest.raises(ValueError):
        create_simulated_ticket(
            incident=incident,
            classification=classification,
            approval_status="Rejected",
        )
    