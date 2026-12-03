import hashlib
import logging
import sqlite3
import tempfile
import uuid

from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.schemas.document import DocumentUploadResponse, DocumentListItem

from app.services.document_loader import load_pdf
from app.services.text_splitter import split_documents
from app.services.embedding_service import generate_embeddings

from app.repositories.vector_repository import (
    get_all_documents,
    get_document_by_id,
    delete_document_by_id,
    check_duplicate_file,
    save_document_with_chunks
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"]
)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB



@router.post("/upload", response_model=DocumentUploadResponse)
def upload_document(file: UploadFile = File(...)):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required"
        )

    if Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    temp_path = None

    try:
        # Read uploaded file
        file_content = file.file.read(MAX_FILE_SIZE + 1)

        # Validate empty file
        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )

        # Validate file size
        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size exceeds the 10 MB limit"
            )

        # Validate PDF signature
        if not file_content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file"
            )

        # Generate SHA-256 hash
        file_hash = hashlib.sha256(file_content).hexdigest()

        # Check duplicate document
        existing_document = check_duplicate_file(file_hash)

        if existing_document:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"This file has already been uploaded as "
                    f"'{existing_document[1]}'"
                )
            )

        # Save PDF temporarily
        with tempfile.NamedTemporaryFile(
            suffix=".pdf",
            delete=False
        ) as temp_file:

            temp_file.write(file_content)
            temp_path = temp_file.name

        # Load PDF
        documents = load_pdf(temp_path)

        if not documents:
            raise HTTPException(
                status_code=400,
                detail="No readable content found in PDF"
            )

        # Split PDF into chunks
        chunks = split_documents(documents)

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No text chunks generated from PDF"
            )

        # Add document metadata
        for chunk in chunks:
            chunk.metadata["filename"] = file.filename
            chunk.metadata["source"] = file.filename

        # Generate embeddings
        embeddings = generate_embeddings(chunks)

        # Generate document ID
        document_id = str(uuid.uuid4())

        # Save document and chunks atomically
        inserted_count = save_document_with_chunks(
            chunks=chunks,
            embeddings=embeddings,
            document_id=document_id,
            filename=file.filename,
            file_hash=file_hash
        )

        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename,
            total_chunks=inserted_count,
            message="Document uploaded successfully"
        )

    except HTTPException:
        raise

    except sqlite3.IntegrityError:
        logger.warning(
            "Duplicate document upload detected during database insertion"
        )

        raise HTTPException(
            status_code=409,
            detail="This document has already been uploaded."
        )

    except Exception:
        logger.exception("Document upload failed")

        raise HTTPException(
            status_code=500,
            detail=(
                "An internal error occurred while uploading the document"
            )
        )

    finally:
        if temp_path and Path(temp_path).exists():
            Path(temp_path).unlink()

        file.file.close()




@router.get("/", response_model=list[DocumentListItem])
def list_documents():

    try:
        documents = get_all_documents()
        return documents

    except Exception:
        logger.exception("Failed to retrieve documents")

        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while retrieving documents."
        )



@router.get("/{document_id}", response_model=DocumentListItem)
def get_document_details(document_id: str):

    try:
        document = get_document_by_id(document_id)

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        return document

    except HTTPException:
        raise

    except Exception:
        logger.exception("Failed to retrieve document details")

        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while retrieving document details."
        )


@router.delete("/{document_id}")
def delete_document(document_id: str):
    try:
        deleted_count = delete_document_by_id(document_id)

        if deleted_count is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        return {
            "message": "Document deleted successfully",
            "document_id": document_id,
            "deleted_chunks": deleted_count
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception("Failed to delete document")
        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while deleting the document."
        )
