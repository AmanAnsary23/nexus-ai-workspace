from langchain_chroma import Chroma

from app.integrations.embedding_model import get_embedding_model
from app.services.document_loader import load_pdf
from app.services.text_splitter import split_documents

def get_vector_story():
    embedding_model = get_embedding_model()

    vector_store = Chroma(
        collection_name="nexus_knowledge_base",
        embedding_function=embedding_model,
        persist_directory="./chroma_db"
    )

    return vector_store

def store_document(chunks):

    vector_store = get_vector_story()

    vector_store.add_documents(chunks)

    return len(chunks)
