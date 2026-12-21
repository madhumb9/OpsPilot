from langchain_core.documents import Document

from opspilot.agents import retrieval_agent


def test_retrieval_agent_passes_text_query_and_updates_state_key(monkeypatch):
    received = {}
    document = Document(
        page_content="VPN troubleshooting steps",
        metadata={"source": "vpn_troubleshooting.txt"},
    )

    def fake_search_runbooks(query, k):
        received["query"] = query
        received["k"] = k
        return [document]

    monkeypatch.setattr(retrieval_agent, "search_runbooks", fake_search_runbooks)

    result = retrieval_agent.retrieval_agent(
        {
            "incident": {
                "title": "VPN unavailable",
                "description": "Users cannot connect",
                "service": "Corporate VPN",
            }
        }
    )

    assert received == {
        "query": "VPN unavailable\nUsers cannot connect\nCorporate VPN",
        "k": 3,
    }
    assert result == {
        "retrieved_documents": [
            {
                "content": "VPN troubleshooting steps",
                "metadata": {"source": "vpn_troubleshooting.txt"},
            }
        ]
    }
