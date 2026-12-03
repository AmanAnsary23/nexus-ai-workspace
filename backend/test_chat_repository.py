
from app.repositories.chat_repository import (
    create_conversation,
    save_message,
    get_recent_messages
)


# Create a conversation
conversation_id = create_conversation()

print("Conversation ID:", conversation_id)


# Save user message
save_message(
    conversation_id,
    "user",
    "What are the working hours at BluePeak?"
)


# Save assistant response
save_message(
    conversation_id,
    "assistant",
    "Working hours are 9:30 AM to 6:00 PM."
)


# Save follow-up question
save_message(
    conversation_id,
    "user",
    "What about the lunch break?"
)


# Retrieve conversation history
messages = get_recent_messages(conversation_id)

print("\nConversation History:")

for message in messages:
    print(message)
