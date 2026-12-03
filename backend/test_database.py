from app.repositories.vector_repository import get_database_connection
import json

connection = get_database_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT id, chunk_text, embedding, metadata
    FROM document_chunks
    LIMIT 1
""")

record = cursor.fetchone()

if record:
    chunk_id, chunk_text, embedding, metadata = record

    print("Chunk ID:", chunk_id)
    print("Chunk Text:", chunk_text[:200])
    print("Embedding Dimensions:", len(json.loads(embedding)))
    print("Metadata:", json.loads(metadata))

connection.close()