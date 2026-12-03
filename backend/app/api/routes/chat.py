
import logging

from fastapi import APIRouter, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag_service import ask_question
from app.services.conversation_service import (
    start_conversation,
    validate_conversation,
    get_conversation_history,
    store_message
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/chat",
    tags=["chat"]
)


@router.post("/ask", response_model=ChatResponse)
def ask_chat_question(request: ChatRequest):

    try:
        # 1. Create or validate conversation
        if request.conversation_id is None:
            conversation_id = start_conversation()

        else:
            conversation_id = request.conversation_id

            if not validate_conversation(conversation_id):
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found"
                )

        # 2. Retrieve previous conversation history
        conversation_history = get_conversation_history(
            conversation_id,
            limit=10
        )

        # 3. Save current user message
        store_message(
            conversation_id,
            "user",
            request.query
        )

        # 4. Generate RAG answer using conversation history
        response = ask_question(
            query=request.query,
            top_k=request.top_k,
            document_ids=request.document_ids,
            conversation_history=conversation_history
        )

        # 5. Save assistant response
        store_message(
            conversation_id,
            "assistant",
            response["answer"]
        )

        # 6. Return response
        return {
            "conversation_id": conversation_id,
            **response
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Error occurred while processing chat request"
        )

        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while processing your request."
        )
