from pathlib import Path

from opspilot.rag import ingestion


def test_load_runbooks_reads_project_knowledge_base():
    documents = ingestion.load_runbooks()

    assert ingestion.KNOWLEDGE_BASE_DIR == (
        Path(__file__).resolve().parents[1] / "data" / "knowledge_base"
    )
    assert any(
        Path(document.metadata["source"]).name == "vpn_troubleshooting.txt"
        for document in documents
    )


def test_load_runbooks_creates_missing_knowledge_base(tmp_path, monkeypatch):
    knowledge_base = tmp_path / "data" / "knowledge_base"
    monkeypatch.setattr(ingestion, "KNOWLEDGE_BASE_DIR", knowledge_base)

    ingestion.load_runbooks()

    assert knowledge_base.is_dir()
