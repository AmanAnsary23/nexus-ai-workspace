
import sqlite3
import uuid

from datetime import datetime, timezone

from app.repositories.vector_repository import get_database_connection


def create_conversation():
    conversation_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    connection = get_database_connection()

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO conversations (id, created_at)
            VALUES (?, ?)
        """, (conversation_id, created_at))

        connection.commit()

        return conversation_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def save_message(conversation_id: str, role: str, content: str):
    if role not in ("user", "assistant"):
        raise ValueError("Invalid message role")

    connection = get_database_connection()

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        cursor = connection.cursor()

        message_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()

        cursor.execute("""
            INSERT INTO chat_messages
            (id, conversation_id, role, content, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            message_id,
            conversation_id,
            role,
            content,
            created_at
        ))

        connection.commit()

        return message_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_recent_messages(conversation_id: str, limit: int = 10):
    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT role, content
            FROM chat_messages
            WHERE conversation_id = ?
            ORDER BY created_at DESC, rowid DESC
            LIMIT ?
        """, (conversation_id, limit))

        records = cursor.fetchall()

        records.reverse()

        return [
            {
                "role": role,
                "content": content
            }
            for role, content in records
        ]

    finally:
        connection.close()



def conversation_exists(conversation_id: str) -> bool:
    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT 1
            FROM conversations
            WHERE id = ?
        """, (conversation_id,))

        return cursor.fetchone() is not None

    finally:
        connection.close()
