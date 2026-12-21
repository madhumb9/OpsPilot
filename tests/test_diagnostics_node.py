
from unittest.mock import patch

from opspilot.graph.nodes import run_diagnostics_node


def test_diagnostics_success():

    state = {
        "incident": {
            "title": "VPN connection failure",
            "description": "Employees cannot connect to the VPN.",
            "service": "Corporate VPN",
            "affected_users": 25,
            "reported_by": "Support Team",
        }
    }

    with patch(
        "opspilot.graph.nodes.check_service_status"
    ) as mock_status, patch(
        "opspilot.graph.nodes.search_similar_incidents"
    ) as mock_history:

        mock_status.return_value = {
            "service": "Corporate VPN",
            "status": "Degraded",
            "simulated": True,
        }

        mock_history.return_value = []

        result = run_diagnostics_node(state)

    assert len(result["diagnostic_results"]) == 2
    assert result["error"] is None


def test_diagnostics_failure():

    state = {
        "incident": {
            "title": "VPN connection failure",
            "description": "Employees cannot connect to the VPN.",
            "service": "Corporate VPN",
            "affected_users": 25,
            "reported_by": "Support Team",
        }
    }

    with patch(
        "opspilot.graph.nodes.check_service_status"
    ) as mock_status:

        mock_status.side_effect = RuntimeError(
            "Simulated service tool failure"
        )

        result = run_diagnostics_node(state)

    assert result["diagnostic_results"] == []
    assert "Diagnostics failed" in result["error"]
