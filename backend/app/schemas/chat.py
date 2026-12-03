
from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=1,
        description="User's question"
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Number of relevant chunks to retrieve"
    )

    document_ids: list[str] | None = Field(
        default=None,
        description="IDs of documents to search"
    )

    conversation_id: str | None = Field(
        default=None,
        description="Existing conversation ID"
    )

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Query cannot contain only whitespace")

        return value


class SourceItem(BaseModel):
    filename: str
    page: int | str
    chunk_id: str


class ChatResponse(BaseModel):
    conversation_id: str
    question: str
    answer: str
    sources: list[SourceItem]
