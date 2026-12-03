import os

from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()


client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)


MODEL_NAME = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")



def rewrite_query(
    question: str,
    conversation_history: list | None = None
):
    if not conversation_history:
        return question

    history_text = "\n".join(
        f"{message['role'].capitalize()}: {message['content']}"
        for message in conversation_history
    )

    response = client.responses.create(
        model=MODEL_NAME,
        input=f"""
    You are a search query rewriting assistant.

    Your task is to rewrite the user's latest question
    into a standalone search query.

    Use conversation history to understand references
    such as "it", "they", "that", or follow-up questions.

    Rules:
    1. Preserve the original meaning.
    2. Resolve ambiguous references using conversation history.
    3. Do not answer the question.
    4. Do not add facts that are not present in the history.
    5. Return only the rewritten search query.
    6. If the question is already standalone, return it unchanged.

    Conversation History:
    {history_text}

    Latest Question:
    {question}

    Rewritten Search Query:
    """
    )

    rewritten_query = response.output_text.strip()

    if not rewritten_query:
        return question

    return rewritten_query



def generate_answer(
    question: str,
    context: str,
    conversation_history: list | None = None
):
    history_text = ""

    if conversation_history:
        history_text = "\n".join(
            f"{message['role'].capitalize()}: {message['content']}"
            for message in conversation_history
        )

    response = client.responses.create(
        model=MODEL_NAME,
        input=f"""
            You are Nexus AI, an enterprise knowledge assistant.

            Answer the user's current question using the provided document context.

            Use conversation history only to understand references and follow-up questions.

            Important rules:
            1. Treat document context as the factual source.
            2. Never treat previous assistant answers as verified facts.
            3. If the answer is unavailable in the document context,
            clearly say that you don't have enough information.
            4. Do not invent information.

            Conversation History:
            {history_text if history_text else "No previous conversation."}

            Document Context:
            {context}

            Current Question:
            {question}
        """
    )

    return response.output_text
