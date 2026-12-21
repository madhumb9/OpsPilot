import pytest
from opspilot.api.schemas import Impact,Urgency,Priority
from opspilot.agents.classifier import calculate_priority

# Test all nine combinations in our priority matrix
@pytest.mark.parametrize(
    ("impact", "urgency", "expected"),
                         [
                            (Impact.HIGH,Urgency.HIGH,Priority.P1),
                            (Impact.HIGH,Urgency.MEDIUM,Priority.P2),
                            (Impact.HIGH,Urgency.LOW,Priority.P2),
                            (Impact.MEDIUM, Urgency.HIGH, Priority.P2),
                            (Impact.MEDIUM, Urgency.MEDIUM, Priority.P3),
                            (Impact.MEDIUM, Urgency.LOW, Priority.P3),

                            (Impact.LOW, Urgency.HIGH, Priority.P3),
                            (Impact.LOW, Urgency.MEDIUM, Priority.P3),
                            (Impact.LOW, Urgency.LOW, Priority.P4),
                         ],
                         )
def test_priority_matrix(impact,urgency,expected):
    result=calculate_priority(
        impact=impact,
        urgency=urgency,
    )
    assert result == expected
#test  security escalation priority
def test_active_security_suspension_return_p1():
    result=calculate_priority(
        impact=Impact.LOW,
        urgency=Urgency.LOW,
        active_security_suspicion=True,
    )
    assert result ==  Priority.P1
    