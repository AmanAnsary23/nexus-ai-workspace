# Nexus AI Workspace

An AI-powered knowledge workspace that turns PDF documents into a
searchable knowledge base and lets users ask context-aware questions
through a Retrieval-Augmented Generation (RAG) pipeline.

Nexus AI Workspace combines document management, semantic and
keyword-based retrieval, and grounded AI responses in one web
application. Users upload PDFs, index their contents, and ask questions
using a conversational interface. The assistant is designed to answer
from retrieved document context and to say when the available context is
insufficient rather than inventing information.

> **Project:** Full-stack AI / RAG application\
> **Frontend:** React, Vite, Tailwind CSS\
> **Backend:** Python, FastAPI\
> **Storage:** Local SQLite-based implementation\
> **LLM provider:** Groq\
> **Embedding model:** `sentence-transformers/all-MiniLM-L6-v2`

------------------------------------------------------------------------

## Table of Contents

-   [Overview](#overview)
-   [Screenshots](#screenshots)
-   [Features](#features)
-   [How It Works](#how-it-works)
-   [RAG Pipeline](#rag-pipeline)
-   [Retrieval Strategy](#retrieval-strategy)
-   [Efficiency, Cost Considerations, and
    Benchmarking](#efficiency-cost-considerations-and-benchmarking)
-   [Resume-Ready Project Highlights](#resume-ready-project-highlights)
-   [Technology Stack](#technology-stack)
-   [Architecture](#architecture)
-   [Project Structure](#project-structure)
-   [Getting Started](#getting-started)
-   [Environment Variables](#environment-variables)
-   [Running the Application](#running-the-application)
-   [API Overview](#api-overview)
-   [Configuration](#configuration)
-   [Use Cases](#use-cases)
-   [Security](#security)
-   [Current Scope and Limitations](#current-scope-and-limitations)
-   [Troubleshooting](#troubleshooting)
-   [Future Improvements](#future-improvements)
-   [Author](#author)
-   [License](#license)

## Overview

Nexus AI Workspace makes information stored in PDF documents easier to
access. It provides a single workspace for managing documents, indexing
their contents, and asking natural-language questions about the indexed
material.

The application uses Retrieval-Augmented Generation:

1.  A user uploads a PDF.
2.  The backend extracts its text and splits it into smaller chunks.
3.  An embedding model converts the chunks into numerical vectors.
4.  The application stores document and vector-related data locally.
5.  A user submits a question through the chat interface.
6.  The backend retrieves relevant chunks using a hybrid retrieval
    strategy.
7.  Retrieved context is passed to the configured language model.
8.  The model generates a response grounded in the supplied context.

The assistant is instructed not to fabricate answers when the retrieved
documents do not contain enough information.

## Screenshots

Add your three application screenshots to `docs/screenshots/` using the
filenames shown below.

### Dashboard

<img width="1902" height="907" alt="Dashboard" src="https://github.com/user-attachments/assets/9d6f2ae0-9b21-4758-99aa-e64d3bbd2df3" />

### Documents

<img width="1897" height="902" alt="Documents 1" src="https://github.com/user-attachments/assets/266e9e37-af85-4517-b296-b2fa2c8932e8" />
<img width="1897" height="906" alt="Documents 2" src="https://github.com/user-attachments/assets/c7179c74-2e6e-4369-9204-2ea134d6cc11" />


### AI Chat

<img width="1902" height="906" alt="Chat" src="https://github.com/user-attachments/assets/c2e923b7-3cb4-4747-ad62-173c623727e1" />


## Features

### Dashboard

-   Displays the total number of documents in the workspace.
-   Displays the total number of indexed knowledge chunks.
-   Shows recently added documents.
-   Loads document statistics from the backend.

### Document Management

-   Upload PDF documents.
-   Validate file type before upload.
-   View document records and indexing information.
-   Search documents by filename.
-   View the number of chunks associated with a document.
-   Delete documents from the workspace.
-   Display loading, error, empty, and success states.

### AI Chat

-   Ask natural-language questions about indexed documents.
-   Retrieve relevant context before answer generation.
-   Generate document-grounded responses.
-   Show source document information where available.
-   Render formatted Markdown responses, including headings, lists,
    tables, and code formatting supported by the interface.
-   Maintain context within the active chat session.

### Grounded Answering

-   Retrieved document context is the factual source for answers.
-   Conversation context can help interpret follow-up questions.
-   Conversation history is not treated as a substitute for document
    evidence.
-   When retrieved context is insufficient, the assistant is instructed
    to say so rather than invent information.

## How It Works

### Document Ingestion

``` text
PDF Upload
    |
    v
FastAPI Upload Route
    |
    v
PDF Text Extraction
    |
    v
Text Chunking
    |
    v
Embedding Generation
    |
    v
Local Document / Vector Storage
    |
    v
Document Available in Workspace
```

### Question Answering

``` text
User Question
    |
    v
Question Processing / Rewriting
    |
    v
Hybrid Retrieval
    |
    v
Relevant Document Chunks
    |
    v
Context Construction
    |
    v
Groq Language Model
    |
    v
Grounded Answer
```

## RAG Pipeline

### 1. PDF Loading

The backend loads PDF documents and extracts their text for downstream
processing.

### 2. Text Chunking

Extracted text is divided into smaller chunks. Chunk overlap helps
preserve context between adjacent chunks.

  Parameter         Development value
  --------------- -------------------
  Chunk size                      500
  Chunk overlap                   100

### 3. Embedding Generation

The project uses `sentence-transformers/all-MiniLM-L6-v2` to generate
embeddings for document chunks.

-   Embedding dimensions: **384**
-   Embeddings are used for semantic similarity retrieval.

### 4. Storage

Document metadata, chunk information, and vector-related data are stored
using the project's local SQLite-based storage implementation.

### 5. Retrieval and Generation

When a question is submitted, the backend retrieves relevant chunks,
builds context, and sends the question with that context to the
configured Groq model.

The model used during development is `openai/gpt-oss-20b`. Configure the
model through the backend settings used by your local setup.

## Retrieval Strategy

The retrieval workflow combines semantic similarity and keyword
matching.

  Retrieval signal       Weight
  -------------------- --------
  Semantic retrieval        70%
  Keyword retrieval         30%

**Semantic retrieval** finds passages that are conceptually related to
the question, even when the wording differs.

**Keyword retrieval** adds a lexical matching signal for important terms
appearing in both the question and document chunks.

**Hybrid retrieval** combines the two signals to rank candidate chunks
before context construction. The backend also includes query rewriting
and context preparation components to support follow-up questions.

## Efficiency, Cost Considerations, and Benchmarking

Nexus AI Workspace is designed to keep retrieval focused and reduce
unnecessary work during question answering. The following are
implemented design choices, not claims of measured percentage savings.

### Implemented Efficiency Choices

  -----------------------------------------------------------------------
  Design choice           What it does            Cost / efficiency
                                                  implication
  ----------------------- ----------------------- -----------------------
  Local embedding model   Generates               Avoids a separate
                          384-dimensional         hosted embedding API
                          embeddings with         request for each
                          `all-MiniLM-L6-v2`      embedding operation;
                                                  local compute is still
                                                  required

  Chunk-based indexing    Splits documents into   Makes retrieval operate
                          500-token chunks with   on relevant passages
                          100-token overlap       instead of repeatedly
                                                  sending entire
                                                  documents to the LLM

  Hybrid retrieval        Combines 70% semantic   Uses complementary
                          retrieval and 30%       relevance signals to
                          keyword retrieval       select context for
                                                  generation

  Context-grounded        Sends retrieved         Keeps the generation
  generation              passages as context to  input focused on
                          the LLM                 selected evidence
                                                  rather than the
                                                  complete document
                                                  collection

  Query rewriting and     Processes questions and Supports follow-up
  context preparation     prepares context for    questions and retrieval
                          retrieval               quality; its impact on
                                                  model-call count must
                                                  be measured
  -----------------------------------------------------------------------

### What Has Not Been Measured Yet

The project does not currently have a verified before-and-after
benchmark for:

-   Percentage reduction in LLM API calls.
-   Percentage reduction in token usage.
-   Percentage reduction in API cost.
-   Average response latency improvement.
-   Retrieval precision, recall, or answer accuracy improvement.

Therefore, no percentage cost saving or AI-call reduction is claimed in
this README. The 70:30 retrieval weights describe the combination of
retrieval signals; they do **not** represent a 70% cost reduction.

### How to Measure Real Cost Savings

To make a defensible performance claim, compare the current
implementation against a clearly defined baseline using the same
documents, questions, model, and test conditions.

Track at least:

  -----------------------------------------------------------------------
  Metric                              Measurement
  ----------------------------------- -----------------------------------
  LLM calls per question              Total LLM requests divided by total
                                      user questions

  Input tokens per question           Total prompt/input tokens divided
                                      by total user questions

  Output tokens per question          Total generated tokens divided by
                                      total user questions

  Cost per question                   Input-token cost plus output-token
                                      cost, using the provider's
                                      applicable pricing

  Average latency                     Total measured response time
                                      divided by completed questions

  Retrieval quality                   Precision@K, Recall@K, or another
                                      documented retrieval evaluation
                                      metric
  -----------------------------------------------------------------------

Use provider-reported token usage and pricing applicable on the date of
the benchmark. Include the benchmark dataset size, number of runs, model
identifier, and measurement date when publishing results.

A percentage reduction can then be calculated as:

``` text
Reduction (%) = ((Baseline - New System) / Baseline) * 100
```

For example, calculate cost reduction using baseline cost per question
and new-system cost per question. Do not publish an example percentage
as a project result unless it comes from an actual recorded benchmark.

## Resume-Ready Project Highlights

The following bullets describe implemented functionality without
inventing performance results. They can be adapted for a resume:

-   Built **Nexus AI Workspace**, a full-stack document intelligence
    application using React, FastAPI, and Retrieval-Augmented Generation
    (RAG), enabling users to upload, index, search, and ask
    natural-language questions about PDF documents.
-   Implemented a **hybrid retrieval pipeline** combining semantic
    similarity (70%) and keyword-based retrieval (30%) to identify
    relevant document chunks before LLM-based answer generation.
-   Integrated `sentence-transformers/all-MiniLM-L6-v2` to generate
    **384-dimensional local embeddings**, avoiding dependency on a
    separate hosted embedding API for vector generation.
-   Developed a PDF ingestion workflow with text extraction, **500-token
    chunking and 100-token overlap**, embedding generation, and
    SQLite-based local storage.
-   Integrated the Groq-hosted `openai/gpt-oss-20b` model to generate
    context-grounded answers and configured the assistant to acknowledge
    when retrieved document context is insufficient.
-   Built REST API endpoints and React interfaces for document upload,
    listing, filename search, deletion, dashboard statistics, and AI
    chat.

**Important:** Keep only the bullets that match the final code in the
repository. Add quantified claims such as cost reduction, fewer LLM
calls, or faster response time only after measuring them against a
documented baseline.

## Technology Stack

  Layer                Technologies
  -------------------- -------------------------------------------
  Frontend             React, Vite, JavaScript
  Styling              Tailwind CSS
  Routing              React Router
  Icons                Lucide React
  Markdown rendering   React Markdown, Remark GFM
  Backend              Python, FastAPI
  API server           Uvicorn
  PDF processing       PyPDFLoader / LangChain document loading
  Embeddings           Sentence Transformers, `all-MiniLM-L6-v2`
  LLM integration      Groq
  Local storage        SQLite-based implementation
  Version control      Git, GitHub

## Architecture

The application uses a frontend-backend architecture:

-   **React frontend:** Dashboard, document management, and AI chat
    interfaces.
-   **FastAPI backend:** API routes and orchestration of ingestion,
    retrieval, and answer generation.
-   **Document processing services:** PDF text extraction, chunking, and
    embedding generation.
-   **Repositories and storage:** Document, conversation-session, and
    vector-related data operations.
-   **LLM integration:** Sends the user question and retrieved context
    to the configured Groq model.

``` mermaid
flowchart TD
    U[User] --> FE[React and Vite Frontend]
    FE --> API[FastAPI Backend]
    API --> ING[Document Ingestion]
    ING --> PDF[PDF Text Extraction]
    PDF --> CHUNK[Text Chunking]
    CHUNK --> EMB[Embedding Generation]
    EMB --> DB[(SQLite-based Storage)]
    API --> RET[Hybrid Retrieval]
    DB --> RET
    RET --> CTX[Context Construction]
    CTX --> LLM[Groq LLM]
    LLM --> API
    API --> FE
```

## Project Structure

``` text
nexus-ai-workspace/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── chat.py
│   │   │       ├── documents.py
│   │   │       └── health.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── integrations/
│   │   │   └── embedding_model.py
│   │   ├── models/
│   │   ├── repositories/
│   │   │   ├── chat_repository.py
│   │   │   └── vector_repository.py
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── context_service.py
│   │   │   ├── conversation_service.py
│   │   │   ├── document_loader.py
│   │   │   ├── embedding_service.py
│   │   │   ├── llm_service.py
│   │   │   ├── rag_service.py
│   │   │   ├── retrieval_service.py
│   │   │   ├── similarity_service.py
│   │   │   ├── text_splitter.py
│   │   │   └── vector_store.py
│   │   ├── workers/
│   │   └── main.py
│   ├── evaluations/
│   ├── knowledge_base/
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── api/
│   │   │   ├── chatApi.js
│   │   │   └── documentApi.js
│   │   ├── components/
│   │   │   └── Sidebar.jsx
│   │   ├── pages/
│   │   │   ├── Chat.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   └── Documents.jsx
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── .env.example
│
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

-   Python 3.10 or later, subject to compatibility with the packages in
    `backend/requirements.txt`.
-   Node.js and npm.
-   Git.
-   A Groq API key.

### 1. Clone the Repository

``` bash
git clone https://github.com/AmanAnsary23/nexus-ai-workspace.git
cd nexus-ai-workspace
```

### 2. Set Up the Backend

``` bash
cd backend
python -m venv venv
```

Activate the virtual environment.

**Windows Command Prompt:**

``` cmd
venv\Scripts\activate
```

**Windows PowerShell:**

``` powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**

``` bash
source venv/bin/activate
```

Install dependencies:

``` bash
pip install -r requirements.txt
```

Create the backend environment file from the example.

**Windows Command Prompt:**

``` cmd
copy .env.example .env
```

**PowerShell:**

``` powershell
Copy-Item .env.example .env
```

**Linux / macOS:**

``` bash
cp .env.example .env
```

Add your Groq API key and any other variables required by
`backend/app/core/config.py` to `backend/.env`.

### 3. Set Up the Frontend

Open a second terminal from the repository root:

``` bash
cd frontend
npm install
```

Create the frontend environment file.

**Windows Command Prompt:**

``` cmd
copy .env.example .env
```

**PowerShell:**

``` powershell
Copy-Item .env.example .env
```

**Linux / macOS:**

``` bash
cp .env.example .env
```

Set the backend API base URL in `frontend/.env`:

``` env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

Update the value if your backend runs on a different host, port, or API
prefix.

## Environment Variables

Never commit real credentials or private environment files. Commit
example files containing placeholder values.

### Backend: `backend/.env.example`

The exact variable names must match `backend/app/core/config.py`. The
Groq key is typically configured as:

``` env
GROQ_API_KEY=enter_your_groq_api_key_here
```

Add any other variables required by the backend configuration to this
example file.

### Frontend: `frontend/.env.example`

``` env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

Vite exposes variables prefixed with `VITE_` to frontend code. Do not
put private API keys or server secrets in frontend environment
variables.

## Running the Application

Run the backend and frontend in separate terminals.

### Start the Backend

From the `backend/` directory, with the virtual environment activated:

``` bash
uvicorn app.main:app --reload
```

The server prints its local address in the terminal. With the default
Uvicorn configuration, API documentation is available at:

-   Swagger UI: `http://127.0.0.1:8000/docs`
-   ReDoc: `http://127.0.0.1:8000/redoc`

### Start the Frontend

From the `frontend/` directory:

``` bash
npm run dev
```

Open the local URL printed by Vite.

## API Overview

The frontend uses the following document operations:

  Operation           Method   Path
  ------------------- -------- -----------------------------------
  List documents      GET      `/api/v1/documents/`
  Upload a PDF        POST     `/api/v1/documents/upload`
  Delete a document   DELETE   `/api/v1/documents/{document_id}`

The backend also contains chat and health routes. Check the running
FastAPI Swagger UI at `/docs` for the exact chat endpoint, request
schemas, response schemas, and current API contract.

## Configuration

The following values describe the development configuration:

  Component                   Value
  --------------------------- ------------------------------------------
  Supported upload format     PDF
  Chunk size                  500
  Chunk overlap               100
  Embedding model             `sentence-transformers/all-MiniLM-L6-v2`
  Embedding dimensions        384
  Semantic retrieval weight   70%
  Keyword retrieval weight    30%
  Development LLM             `openai/gpt-oss-20b` through Groq

Values may change as the project evolves. Refer to the backend
configuration and service modules for the current implementation.

## Use Cases

-   Find a policy or rule inside an employee handbook.
-   Ask questions about information contained in uploaded PDFs.
-   Retrieve relevant passages without manually searching an entire
    document.
-   Manage multiple PDF documents from one workspace.
-   Ask follow-up questions using the active chat session's context.

## Security

-   Keep backend `.env` files out of version control.
-   Never commit API keys, tokens, passwords, or private credentials.
-   Keep `.env.example` files limited to placeholder values.
-   Do not expose server-side secrets through frontend `VITE_`
    variables.
-   Validate uploaded files on the backend.
-   Before public deployment, add appropriate authentication,
    authorization, upload limits, rate limiting, logging, and production
    CORS configuration.

## Current Scope and Limitations

The current implementation focuses on local PDF ingestion,
document-grounded retrieval, and chat.

-   PDF is the supported document upload format.
-   The project uses a local backend and SQLite-based storage
    implementation.
-   Chat context is maintained within the active session; persistent
    conversation history across sessions is not part of the current UI
    scope.
-   Authentication, multi-user access control, and production deployment
    infrastructure are not included in the current scope.
-   Retrieval quality depends on PDF text extraction, chunking,
    embedding quality, and the relevance of indexed content.

## Troubleshooting

### Backend cannot find the Groq API key

-   Confirm that `backend/.env` exists.
-   Check that the variable name matches the backend configuration.
-   Confirm that the key is valid.
-   Restart the backend after changing environment variables.

### Frontend cannot connect to the backend

-   Confirm that FastAPI is running.
-   Check `VITE_API_BASE_URL` in `frontend/.env`.
-   Confirm that the URL includes the correct API prefix.
-   Check the browser console and backend terminal for errors.
-   Restart Vite after changing environment variables.

### PDF upload or indexing fails

-   Confirm that the file is a valid PDF.
-   Check the backend terminal for extraction or indexing errors.
-   Confirm that backend dependencies are installed.
-   Check that the backend process can write to its configured storage
    location.

### The assistant cannot find an answer

-   Confirm that the document uploaded and indexed successfully.
-   Ask a question related to the uploaded document.
-   Try important terms that appear in the source document.
-   Remember that the assistant is designed to avoid unsupported answers
    when retrieved context is insufficient.

## Future Improvements

Potential future enhancements include:

-   Persistent conversation history.
-   User authentication and workspace-level access control.
-   Support for additional document formats.
-   More extensive retrieval evaluation and ranking.
-   Background ingestion for large documents.
-   Production deployment, monitoring, and structured logging.
-   More detailed source citations and passage-level references.
-   Automated tests for API, ingestion, retrieval, and frontend
    workflows.

## Author

**Aman Ansary**

-   GitHub: [@AmanAnsary23](https://github.com/AmanAnsary23)
-   Project: [Nexus AI
    Workspace](https://github.com/AmanAnsary23/nexus-ai-workspace)

## License

No license has been specified yet. Until a license is added to the
repository, all rights remain reserved by default. Add a `LICENSE` file
if you want to grant others explicit permission to use, modify, or
distribute this project.
