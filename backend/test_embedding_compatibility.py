import json
import math

from app.integrations.embedding_model import get_embedding_model
from app.repositories.vector_repository import get_all_document_chunks


records = get_all_document_chunks()

if not records:
    raise RuntimeError("No document embeddings found!")

# Select 5 existing chunks
sample_records = records[:5]

model = get_embedding_model()

texts = [record[1] for record in sample_records]

# Generate embeddings using our new implementation
new_embeddings = model.embed_documents(texts)

for record, new_embedding in zip(sample_records, new_embeddings):

    chunk_id, chunk_text, stored_json, metadata = record

    stored_embedding = json.loads(stored_json)

    dot_product = sum(
        a * b for a, b in zip(stored_embedding, new_embedding)
    )

    stored_norm = math.sqrt(sum(x * x for x in stored_embedding))
    new_norm = math.sqrt(sum(x * x for x in new_embedding))

    similarity = dot_product / (stored_norm * new_norm)

    print(f"\nChunk ID: {chunk_id}")
    print(f"Dimensions: {len(new_embedding)}")
    print(f"Stored norm: {stored_norm:.6f}")
    print(f"New norm: {new_norm:.6f}")
    print(f"Cosine similarity: {similarity:.8f}")