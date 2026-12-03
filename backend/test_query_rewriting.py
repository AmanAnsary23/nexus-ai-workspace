
from app.services.llm_service import rewrite_query


question = "What are the standard working hours at BluePeak Solutions?"

rewritten_query = rewrite_query(
    question,
    conversation_history=None
)

print("Original Question:", question)
print("Rewritten Query:", rewritten_query)
