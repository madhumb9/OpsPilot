from opspilot.graph.state import IncidentState
from opspilot.rag.retrieval import search_runbooks

def retrieval_agent(state: IncidentState):
    incident = state["incident"]

    query = "\n".join(
        (incident["title"], incident["description"], incident["service"])
    )

    documents = search_runbooks(query, k=3)

    retrieved_documents = [
        {
            "content": document.page_content,
            "metadata": document.metadata,
        }
        for document in documents
    ]

    return {
        "retrieved_documents": retrieved_documents
    }