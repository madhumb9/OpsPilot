from langchain_core.documents import Document

from opspilot.rag.chunking import split_documents


def test_split_documents_accepts_documents_and_preserves_content():
    document = Document(page_content="VPN connection issue.")

    chunks = split_documents([document])

    assert len(chunks) == 1
    assert chunks[0].page_content == document.page_content
