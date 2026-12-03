from pydantic import BaseModel

class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    total_chunks: int
    message: str

class DocumentListItem(BaseModel):
    document_id: str
    filename: str
    total_chunks: int