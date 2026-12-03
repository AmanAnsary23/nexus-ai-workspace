
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export const fetchDocuments = async () => {
  const response = await fetch(`${API_BASE_URL}/documents/`);

  if (!response.ok) {
    throw new Error("Failed to fetch documents");
  }

  return response.json();
};

export const uploadDocument = async (file) => {
  const formData = new FormData();

  formData.append("file", file);

  const response = await fetch(
    `${API_BASE_URL}/documents/upload`,
    {
      method: "POST",
      body: formData,
    }
  );

  if (!response.ok) {
    const errorData = await response.json().catch(() => null);
    throw new Error(
      errorData?.detail || "Document upload failed"
    );
  }

  return response.json();
};

export const deleteDocument = async (documentId) => {
  const response = await fetch(
    `${API_BASE_URL}/documents/${encodeURIComponent(documentId)}`,
    {
      method: "DELETE",
    }
  );

  if (!response.ok) {
    const errorData = await response.json().catch(() => null);

    throw new Error(
      errorData?.detail || "Failed to delete document."
    );
  }

  return response.json();
};
