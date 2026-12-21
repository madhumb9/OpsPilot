from datetime import datetime, timezone
from types import SimpleNamespace

from sqlalchemy import create_engine, text

from opspilot.api import routes
from opspilot.database import repository


def test_ticket_api_includes_creation_date(monkeypatch):
    created_at = datetime(2026, 12, 19, 9, 30, tzinfo=timezone.utc)
    ticket = SimpleNamespace(
        ticket_id="TKT-123",
        incident_id="INC-123",
        priority="P2",
        status="Open",
        simulated=True,
        created_at=created_at,
    )
    monkeypatch.setattr(routes, "get_all_tickets", lambda: [ticket])

    assert routes.list_tickets()[0]["created_at"] == created_at


def test_init_db_backfills_ticket_creation_date_for_existing_database(
    tmp_path, monkeypatch
):
    engine = create_engine(f"sqlite:///{tmp_path / 'legacy.db'}")
    with engine.begin() as connection:
        connection.execute(
            text(
                """
                CREATE TABLE incidents (
                    id TEXT PRIMARY KEY,
                    created_at DATETIME
                )
                """
            )
        )
        connection.execute(
            text(
                """
                CREATE TABLE approvals (
                    id INTEGER PRIMARY KEY,
                    incident_id TEXT,
                    approved_at DATETIME
                )
                """
            )
        )
        connection.execute(
            text(
                """
                CREATE TABLE tickets (
                    ticket_id TEXT PRIMARY KEY,
                    incident_id TEXT,
                    priority TEXT,
                    status TEXT,
                    simulated BOOLEAN
                )
                """
            )
        )
        connection.execute(
            text(
                """
                INSERT INTO incidents (id, created_at) VALUES
                    ('INC-APPROVED', '2026-12-19 08:00:00'),
                    ('INC-LEGACY', '2026-12-18 08:00:00')
                """
            )
        )
        connection.execute(
            text(
                """
                INSERT INTO approvals (incident_id, approved_at)
                VALUES ('INC-APPROVED', '2026-12-19 08:05:00')
                """
            )
        )
        connection.execute(
            text(
                """
                INSERT INTO tickets
                    (ticket_id, incident_id, priority, status, simulated)
                VALUES
                    ('TKT-APPROVED', 'INC-APPROVED', 'P2', 'Open', 1),
                    ('TKT-LEGACY', 'INC-LEGACY', 'P3', 'Open', 1)
                """
            )
        )
    monkeypatch.setattr(repository, "engine", engine)

    repository.init_db()

    with engine.connect() as connection:
        tickets = dict(
            connection.execute(
                text("SELECT ticket_id, created_at FROM tickets")
            ).all()
        )
    assert tickets == {
        "TKT-APPROVED": "2026-12-19 08:05:00",
        "TKT-LEGACY": "2026-12-18 08:00:00",
    }
