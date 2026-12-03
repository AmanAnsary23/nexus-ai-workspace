
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export const sendChatMessage = async ({
  query,
  conversationId = null,
  documentIds = null,
  topK = 3,
}) => {
  const response = await fetch(`${API_BASE_URL}/chat/ask`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      query,
      top_k: topK,
      document_ids: documentIds,
      conversation_id: conversationId,
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => null);

    throw new Error(
      errorData?.detail || "Failed to get AI response."
    );
  }

  return response.json();
};
