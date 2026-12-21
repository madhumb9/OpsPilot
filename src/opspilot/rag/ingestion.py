from pathlib import Path
from langchain_community.document_loaders import(DirectoryLoader,TextLoader)


PROJECT_ROOT=Path(__file__).resolve().parents[3]
KNOWLEDGE_BASE_DIR=PROJECT_ROOT/"data"/"knowledge_base"

def load_runbooks():
    KNOWLEDGE_BASE_DIR.mkdir(parents=True, exist_ok=True)

    #load all .txt documents
    loader=DirectoryLoader(
        str(KNOWLEDGE_BASE_DIR),
        glob="**/*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding":"utf-8"},
        show_progress=False
    )
    docuements=loader.load()
    return docuements
   