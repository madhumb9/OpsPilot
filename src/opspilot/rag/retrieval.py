from pathlib import Path
from langchain_chroma import Chroma

from opspilot.rag.chunking import split_documents
from opspilot.rag.embeddings import get_embedding_model
from opspilot.rag.ingestion import load_runbooks

# Locate the project root
PROJECT_ROOT = Path(__file__).resolve().parents[4]

# Persistent ChromaDB storage
CHROMA_DIR = PROJECT_ROOT / "vector_db"

COLLECTION_NAME = "opspilot_knowledge_base"

def create_vector_store():
    #load technical runbooks
    documents=load_runbooks()
    
    #split documents into chunks
    chunks=split_documents(documents)
    
    #load embedding model
    embedding_model=get_embedding_model()
    
    #create chromaDB vector store
    vector_store=Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIR)
    )
    
    return vector_store

def get_vector_store():
    embedding_model=get_embedding_model()
    vector_store=Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model,
        persist_directory=str(CHROMA_DIR)
    )
    return vector_store

def search_runbooks(query:str,k:int =3):
    vector_store=get_vector_store()
    results=vector_store.similarity_search(
        query=query,k=5
    )
    return results

    