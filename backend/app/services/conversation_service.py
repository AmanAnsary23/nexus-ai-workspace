
from app.repositories.chat_repository import (
    create_conversation,
    save_message,
    get_recent_messages,
    conversation_exists
)


def start_conversation():
    return create_conversation()


def store_message(
    conversation_id: str,
    role: str,
    content: str
):
    return save_message(
        conversation_id,
        role,
        content
    )


def get_conversation_history(
    conversation_id: str,
    limit: int = 10
):
    return get_recent_messages(
        conversation_id,
        limit
    )

def validate_conversation(conversation_id: str) -> bool:
    return conversation_exists(conversation_id)