from pathlib import Path

import requests
from streamlit.testing.v1 import AppTest


def test_clear_button_resets_incident_form(monkeypatch):
    class EmptyResponse:
        ok = True

        @staticmethod
        def json():
            return []

    monkeypatch.setattr(
        requests,
        "get",
        lambda *args, **kwargs: EmptyResponse(),
    )
    dashboard = Path(__file__).resolve().parents[1] / "frontend" / "dashboard.py"
    app = AppTest.from_file(str(dashboard)).run()

    clear_button = next(
        button for button in app.button if button.label == "↻  Clear"
    )
    clear_button.click().run()

    assert not app.exception
    assert app.text_input[0].value == ""
    assert app.text_area[0].value == ""
    assert app.selectbox[0].value is None
    assert app.number_input[0].value == 1
    assert app.selectbox[1].value is None


def test_affected_users_accepts_manual_positive_integer(monkeypatch):
    class EmptyResponse:
        ok = True

        @staticmethod
        def json():
            return []

    monkeypatch.setattr(
        requests,
        "get",
        lambda *args, **kwargs: EmptyResponse(),
    )
    submitted_incidents = []

    class FailedResponse:
        ok = False
        text = "Expected test response"

    def capture_post(url, **kwargs):
        submitted_incidents.append(kwargs["json"])
        return FailedResponse()

    monkeypatch.setattr(requests, "post", capture_post)
    dashboard = Path(__file__).resolve().parents[1] / "frontend" / "dashboard.py"
    app = AppTest.from_file(str(dashboard)).run()

    affected_users = app.number_input[0]
    assert affected_users.value == 25
    assert affected_users.min == 1

    analyze_button = next(
        button for button in app.button if "Analyze Incident" in button.label
    )
    affected_users.set_value(37)
    analyze_button.click().run()
    assert app.number_input[0].value == 37
    assert submitted_incidents[0]["affected_users"] == 37


def test_view_all_buttons_expand_history_tables(monkeypatch):
    class FakeResponse:
        ok = True

        def __init__(self, value):
            self.value = value

        def json(self):
            return self.value

    incidents = [
        {
            "incident_id": f"INC-{index}",
            "title": f"Incident {index}",
            "service": "Corporate VPN",
            "priority": "P2",
            "created_at": "2026-12-19T10:00:00",
        }
        for index in range(1, 5)
    ]
    tickets = [
        {
            "ticket_id": f"TKT-{index}",
            "incident_id": f"INC-{index}",
            "priority": "P2",
            "status": "Open",
            "created_at": "2026-12-19T10:00:00",
        }
        for index in range(1, 5)
    ]

    def fake_get(url, **kwargs):
        return FakeResponse(tickets if url.endswith("/tickets") else incidents)

    monkeypatch.setattr(requests, "get", fake_get)
    dashboard = Path(__file__).resolve().parents[1] / "frontend" / "dashboard.py"
    app = AppTest.from_file(str(dashboard)).run()

    assert "INC-4" not in "".join(item.value for item in app.markdown)
    app.button(key="incident_view_all").click().run()
    assert "INC-4" in "".join(item.value for item in app.markdown)

    assert "TKT-4" not in "".join(item.value for item in app.markdown)
    app.button(key="ticket_view_all").click().run()
    assert "TKT-4" in "".join(item.value for item in app.markdown)


def test_selecting_incident_shows_its_details_in_analysis(monkeypatch):
    class FakeResponse:
        ok = True

        def __init__(self, value):
            self.value = value

        def json(self):
            return self.value

    incidents = [
        {
            "incident_id": "INC-SELECT",
            "title": "VPN outage",
            "description": "Remote employees cannot connect to VPN.",
            "service": "Corporate VPN",
            "affected_users": 12,
            "reported_by": "IT Operations",
            "category": "Network",
            "impact": "High",
            "urgency": "Medium",
            "priority": "P2",
            "created_at": "2026-12-19T10:00:00",
        }
    ]

    def fake_get(url, **kwargs):
        return FakeResponse(incidents if url.endswith("/incidents") else [])

    monkeypatch.setattr(requests, "get", fake_get)
    dashboard = Path(__file__).resolve().parents[1] / "frontend" / "dashboard.py"
    app = AppTest.from_file(str(dashboard)).run()

    app.selectbox(key="history_incident_select").select("INC-SELECT").run()
    markup = "".join(item.value for item in app.markdown)

    assert "INC-SELECT" in markup
    assert "Incident Description" in markup
    assert "Remote employees cannot connect to VPN." in markup
    assert "IT Operations" in markup
    assert "Affected users" in markup


def test_sidebar_navigation_links_to_dashboard_sections(monkeypatch):
    class EmptyResponse:
        ok = True

        @staticmethod
        def json():
            return []

    monkeypatch.setattr(
        requests,
        "get",
        lambda *args, **kwargs: EmptyResponse(),
    )
    dashboard = Path(__file__).resolve().parents[1] / "frontend" / "dashboard.py"
    app = AppTest.from_file(str(dashboard)).run()
    markup = "".join(item.value for item in app.markdown)

    navigation = [
        app.button(key=f"nav_{section}").label.split("  ", 1)[-1]
        for section in (
            "dashboard",
            "create_panel",
            "history_panel",
            "ticket_panel",
            "reports",
        )
    ]
    assert navigation == [
        "Dashboard",
        "Create Incident",
        "Incident History",
        "Ticket History",
        "Reports",
    ]
    for section in ("dashboard", "create_panel", "history_panel", "ticket_panel", "reports"):
        assert f'id="{section}"' in markup
    assert "Incident Reports" in markup

    app.button(key="nav_history_panel").click().run()
    assert app.session_state["active_section"] == "history_panel"
