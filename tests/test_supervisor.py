import pytest

from opspilot.agents.supervisor import supervisor


def test_supervisor_routes_human_review_before_classification():
    assert supervisor({"requires_human_review": True}) == "human_review"


def test_supervisor_reports_missing_classification():
    with pytest.raises(ValueError, match="incident classification is missing"):
        supervisor({"requires_human_review": False})


def test_supervisor_routes_classified_incident_to_investigation():
    state = {
        "requires_human_review": False,
        "classification": {"category": "Network"},
    }

    assert supervisor(state) == "investigate"
