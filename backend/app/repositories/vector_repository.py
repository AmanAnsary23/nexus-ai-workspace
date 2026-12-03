import sqlite3
from pathlib import Path
import json
import uuid


DATABASE_PATH = Path(__file__).resolve().parents[2] / "nexus_vectors.db"


def get_database_connection():
    connection = sqlite3.connect(DATABASE_PATH)

    return connection


def initialize_database():
    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        # Document chunks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS document_chunks (
                id TEXT PRIMARY KEY,
                chunk_text TEXT NOT NULL,
                embedding TEXT NOT NULL,
                metadata TEXT,
                document_id TEXT
            )
        """)

        # Documents table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                document_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                file_hash TEXT NOT NULL UNIQUE,
                total_chunks INTEGER NOT NULL
            )
        """)

        # Conversations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL
            )
        """)

        # Chat messages table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id TEXT PRIMARY KEY,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            )
        """)

        # Index for faster conversation history retrieval
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_chat_messages_conversation
            ON chat_messages(conversation_id)
        """)

        # Existing document_id migration
        cursor.execute("PRAGMA table_info(document_chunks)")
        columns = [column[1] for column in cursor.fetchall()]

        if "document_id" not in columns:
            cursor.execute("""
                ALTER TABLE document_chunks
                ADD COLUMN document_id TEXT
            """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()



def insert_document_chunks(chunks, embeddings, document_id=None):

    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count mismatch")

    if document_id is None:
        document_id = str(uuid.uuid4())

    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        records = []

        for chunk, embedding in zip(chunks, embeddings):
            chunk_id = str(uuid.uuid4())

            records.append((
                chunk_id,
                chunk.page_content,
                json.dumps(embedding),
                json.dumps(chunk.metadata),
                document_id
            ))

        cursor.executemany(
            """
            INSERT INTO document_chunks
            (id, chunk_text, embedding, metadata, document_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            records
        )

        connection.commit()

        return len(records)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_all_document_chunks(document_ids: list[str] | None = None):
    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        if document_ids is None:
            cursor.execute("""
                SELECT id, chunk_text, embedding, metadata, document_id
                FROM document_chunks
            """)
        else:
            if not document_ids:
                return []

            placeholders = ", ".join("?" for _ in document_ids)

            cursor.execute(
                f"""
                SELECT id, chunk_text, embedding, metadata, document_id
                FROM document_chunks
                WHERE document_id IN ({placeholders})
                """,
                document_ids
            )

        return cursor.fetchall()

    finally:
        connection.close()


def assign_existing_document_id():
    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE document_chunks
            SET document_id = ?
            WHERE document_id IS NULL
        """, ("northstar_employee_handbook",))

        updated_count = cursor.rowcount

        connection.commit()

        return updated_count

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_all_documents():
    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT document_id, COUNT(*), MIN(metadata)
            FROM document_chunks
            GROUP BY document_id
        """)

        records = cursor.fetchall()

        documents = []

        for document_id, total_chunks, metadata_json in records:
            metadata = json.loads(metadata_json) if metadata_json else {}

            filename = metadata.get("filename")

            if not filename:
                source = metadata.get("source", "Unknown")
                filename = Path(source).name

            documents.append({
                "document_id": document_id,
                "filename": filename,
                "total_chunks": total_chunks
            })

        return documents

    finally:
        connection.close()



def get_document_by_id(document_id: str):
    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT document_id, COUNT(*), MIN(metadata)
            FROM document_chunks
            WHERE document_id = ?
            GROUP BY document_id
        """, (document_id,))

        record = cursor.fetchone()

        if record is None:
            return None

        document_id, total_chunks, metadata_json = record

        metadata = json.loads(metadata_json) if metadata_json else {}

        filename = metadata.get("filename")

        if not filename:
            source = metadata.get("source", "Unknown")
            filename = Path(source).name

        return {
            "document_id": document_id,
            "filename": filename,
            "total_chunks": total_chunks
        }

    finally:
        connection.close()



def delete_document_by_id(document_id: str):
    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT document_id
            FROM documents
            WHERE document_id = ?
        """, (document_id,))

        registered_document = cursor.fetchone()

        cursor.execute("""
            SELECT COUNT(*)
            FROM document_chunks
            WHERE document_id = ?
        """, (document_id,))

        existing_count = cursor.fetchone()[0]

        if registered_document is None and existing_count == 0:
            return None

        cursor.execute("""
            DELETE FROM document_chunks
            WHERE document_id = ?
        """, (document_id,))

        deleted_count = cursor.rowcount

        cursor.execute("""
            DELETE FROM documents
            WHERE document_id = ?
        """, (document_id,))

        connection.commit()

        return deleted_count

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()



def check_duplicate_file(file_hash: str):
    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT document_id, filename
            FROM documents
            WHERE file_hash = ?
        """, (file_hash,))

        return cursor.fetchone()

    finally:
        connection.close()


def register_document(document_id: str, filename: str,
                      file_hash: str, total_chunks: int):
    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO documents
            (document_id, filename, file_hash, total_chunks)
            VALUES (?, ?, ?, ?)
        """, (document_id, filename, file_hash, total_chunks))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()



def save_document_with_chunks(
    chunks,
    embeddings,
    document_id: str,
    filename: str,
    file_hash: str
):
    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count mismatch")

    if not chunks:
        raise ValueError("No document chunks provided")

    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        # Register document
        cursor.execute("""
            INSERT INTO documents
            (document_id, filename, file_hash, total_chunks)
            VALUES (?, ?, ?, ?)
        """, (
            document_id,
            filename,
            file_hash,
            len(chunks)
        ))

        # Prepare chunk records
        records = []

        for chunk, embedding in zip(chunks, embeddings):
            chunk_id = str(uuid.uuid4())

            records.append((
                chunk_id,
                chunk.page_content,
                json.dumps(embedding),
                json.dumps(chunk.metadata),
                document_id
            ))

        # Insert all chunks
        cursor.executemany("""
            INSERT INTO document_chunks
            (id, chunk_text, embedding, metadata, document_id)
            VALUES (?, ?, ?, ?, ?)
        """, records)

        connection.commit()

        return len(records)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
