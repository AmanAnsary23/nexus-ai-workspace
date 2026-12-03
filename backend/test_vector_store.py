from app.services.document_loader import load_pdf
from app.services.text_splitter import split_documents
from app.services.embedding_service import generate_embeddings
from app.repositories.vector_repository import (
    initialize_database,
    insert_document_chunks
)


PDF_PATH = "knowledge_base/employee_handbook.pdf"


# Initialize database
initialize_database()

# Load PDF
documents = load_pdf(PDF_PATH)

# Split documents
chunks = split_documents(documents)

# Generate embeddings
embeddings = generate_embeddings(chunks)

# Store chunks and embeddings
stored_count = insert_document_chunks(chunks, embeddings)

print(f"Total chunks: {len(chunks)}")
print(f"Total embeddings: {len(embeddings)}")
print(f"Successfully stored: {stored_count}")