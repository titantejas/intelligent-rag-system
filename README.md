# Intelligent RAG System

A locally hosted document question-answering platform using FastAPI, OCR and document extraction, embeddings, ChromaDB and local LLMs. It includes JWT authentication, user-specific document management and administrator access.

# RAG System --- Intelligent PDF Analysis with Local AI

A locally hosted Retrieval-Augmented Generation (RAG) application for
uploading PDF documents, retrieving relevant passages, and asking
questions grounded in those documents. The application includes user
authentication, document management, an administration panel, and a
local AI model comparison interface.

> **Status:** Local development project. PDF upload, embedding
> generation, ChromaDB storage, and query API have been tested. Review
> the security checklist before exposing the application publicly.

## Screenshots

### Administration dashboard and PDF upload

![Administration dashboard and PDF
upload](docs/screenshots/admin-dashboard-upload.webp)

### AI model comparison

![AI model comparison for Llama 3.2, Qwen 2.5 and Gemma
2](docs/screenshots/ai-model-comparison.webp)

The comparison screenshot shows one observed run using the same
retrieved RAG context for all three models. The displayed semantic
scores are estimates, not verified factual-accuracy measurements.

### Uploaded documents and question answering

![Uploaded documents and question answering
interface](docs/screenshots/documents-and-questions.webp)

## Features

-   PDF upload and document text extraction.
-   OCR support for scanned-PDF processing.
-   Text cleaning, chunking, embedding generation and vector retrieval.
-   Document-grounded question answering using a local LLM.
-   Local inference through Ollama and LangChain `ChatOllama`.
-   BGE-small sentence-transformer embeddings.
-   ChromaDB vector storage.
-   SQLite-backed user and document metadata.
-   JWT-based authentication and password hashing.
-   User-specific document access and administrative access.
-   Document listing and deletion.
-   Multi-model comparison using Llama 3.2, Qwen 2.5 and Gemma 2.
-   Response-time and estimated semantic evaluation display.
-   React/Vite web interface with dark/light mode.

## Architecture

``` text
React + Vite Frontend
        |
        | HTTP / REST
        v
FastAPI Backend
  |       |        |
  |       |        +--> Authentication (JWT / password hashing)
  |       |
  |       +------------> Document and query APIs
  |
  v
PDF Processing / OCR
        |
        v
Text Cleaning and Chunking
        |
        v
Sentence Transformers
BAAI/bge-small-en-v1.5 (384 dimensions)
        |
        v
ChromaDB Vector Store
        |
        v
Retriever -> RAG Context Builder
        |
        v
Ollama + LangChain ChatOllama
(Llama 3.2 / Qwen 2.5 / Gemma 2)
        |
        v
Generated Answer / Model Comparison

SQLite: users and document metadata
Local data directory: uploads, ChromaDB, model files and logs
```

### RAG workflow

1.  A user authenticates and uploads a PDF.
2.  The backend extracts text and uses OCR where supported for scanned
    pages.
3.  Extracted text is cleaned and split into chunks.
4.  `BAAI/bge-small-en-v1.5` converts chunks into 384-dimensional
    normalized embeddings.
5.  ChromaDB stores vectors and metadata.
6.  A user submits a question.
7.  The retriever finds relevant chunks within the permitted document
    scope.
8.  The RAG pipeline builds document context from retrieved chunks.
9.  Ollama generates an answer using the supplied context.
10. The frontend displays the answer and, where enabled, retrieved
    sources or model comparison.

## Technology stack

  Layer                 Technology
  --------------------- -------------------------------------------------
  Frontend              React, Vite, JavaScript, CSS
  Backend               Python, FastAPI, Uvicorn
  LLM integration       LangChain, `langchain-ollama`, Ollama
  LLMs                  Llama 3.2 3B, Qwen 2.5 3B, Gemma 2 2B
  Embeddings            Sentence Transformers, `BAAI/bge-small-en-v1.5`
  Vector database       ChromaDB
  Relational database   SQLite
  PDF processing        PyMuPDF and project OCR dependencies
  Authentication        JWT and password hashing
  Testing               Pytest

## Model comparison

Model tags used by the comparison feature:

  Display name   Ollama tag
  -------------- ---------------
  Llama 3.2      `llama3.2:3b`
  Qwen 2.5       `qwen2.5:3b`
  Gemma 2        `gemma2:2b`

The attached comparison screenshot records this particular run:

  Model            Response time   Overall semantic score
  -------------- --------------- ------------------------
  Llama 3.2 3B         12.99 sec                    76.2%
  Qwen 2.5 3B          11.43 sec                    70.0%
  Gemma 2 2B           13.66 sec                    72.7%

These are example results from the screenshot, not guaranteed
benchmarks. The UI labels relevance, groundedness and context coverage
as semantic estimates; they do not independently verify factual
correctness. Results vary with hardware load, prompts, retrieved
context, model versions and evaluation implementation.

## Hardware and local inference

Development machine:

-   Windows
-   16 GB RAM
-   NVIDIA GeForce RTX 3050, 4 GB VRAM
-   Python virtual environment
-   Ollama local model runtime

The embedding model is stored locally at:

``` text
data/models/bge-small-en-v1.5
```

On a 4 GB GPU, free VRAM may be limited by Windows and other
applications. CPU inference is available as a fallback. A tested
LangChain configuration successfully ran Llama 3.2 3B on CPU with
`num_gpu=0` and `num_ctx=2048`. This is a fallback/diagnostic setting,
not a universal performance recommendation.

## Repository structure

Representative structure based on the current project organization.
Confirm against the final working tree before publishing.

``` text
rag-system/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── auth.py
│   │   │   ├── documents.py
│   │   │   ├── query.py
│   │   │   └── upload.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   ├── dependencies.py
│   │   │   ├── logging.py
│   │   │   ├── paths.py
│   │   │   └── security.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── answer_evaluator.py
│   │   │   ├── chunker.py
│   │   │   ├── document_processor.py
│   │   │   ├── document_store.py
│   │   │   ├── embeddings.py
│   │   │   ├── llm.py
│   │   │   ├── multi_llm.py
│   │   │   ├── pdf_processor.py
│   │   │   ├── rag_pipeline.py
│   │   │   ├── retriever.py
│   │   │   └── vector_store.py
│   │   └── utils/
│   ├── tests/
│   ├── create_admin.py
│   ├── requirements.txt
│   └── run_server.py
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
├── data/                  # Local runtime data; do not commit
├── docs/
│   └── screenshots/
├── .env.example
├── .gitignore
└── README.md
```

## Prerequisites

Install:

1.  Python 3.10 or the version supported by the project dependencies.
2.  Node.js and npm.
3.  Ollama for Windows.
4.  Git (if cloning or using version control).

Ollama: https://ollama.com/

Pull the models used by the comparison feature:

``` powershell
ollama pull llama3.2:3b
ollama pull qwen2.5:3b
ollama pull gemma2:2b
```

The current default LLM configured in the LLM service is `llama3.2:3b`.

## Installation

### 1. Clone or open the project

``` powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd rag-system
```

Alternatively, open your existing project folder in VS Code.

### 2. Create the backend environment

``` powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install backend requirements

``` powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If the repository includes a separately maintained lock file, follow its
installation instructions too.

### 4. Download the embedding model

From the `backend` directory, run:

``` powershell
python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='BAAI/bge-small-en-v1.5', local_dir='../data/models/bge-small-en-v1.5')"
```

The initial download requires internet access. The application can then
load the model from local files.

### 5. Install frontend packages

From the project root:

``` powershell
cd frontend
npm install
```

## Configuration

Create `.env` from `.env.example` and set values required by the actual
configuration modules. Do not commit `.env`; it may contain secrets and
machine-specific paths.

The path configuration supports:

  -----------------------------------------------------------------------
  Variable                            Purpose
  ----------------------------------- -----------------------------------
  `RAG_DATA_DIR`                      Optional writable runtime-data
                                      directory

  `RAG_EMBEDDING_MODEL_DIR`           Optional explicit embedding model
                                      path if supported by the active
                                      embedding implementation
  -----------------------------------------------------------------------

When `RAG_DATA_DIR` is not set, the development path module uses the
project-level `data` directory. Verify exact variable names and required
secrets against `backend/app/core/config.py` and
`backend/app/core/security.py` before deployment.

## Running the application

### Start the backend

From `backend`, with `.venv` activated:

``` powershell
python run_server.py
```

Backend URL:

``` text
http://127.0.0.1:8000
```

### Start the frontend

Open a second terminal:

``` powershell
cd frontend
npm run dev
```

Vite normally serves the frontend at:

``` text
http://localhost:5173
```

Use the URL printed by Vite if it selects another port.

### Verify Ollama

Ensure the Ollama service is running:

``` powershell
ollama list
ollama run llama3.2:3b
```

## API overview

Interactive API documentation:

``` text
http://127.0.0.1:8000/docs
```

Routes observed during development:

  --------------------------------------------------------------------------------
  Method                  Endpoint                         Purpose
  ----------------------- -------------------------------- -----------------------
  POST                    `/api/auth/login`                Authenticate a user

  GET                     `/api/auth/me`                   Return current-user
                                                           information

  GET                     `/api/documents`                 List documents
                                                           available to the
                                                           current user

  POST                    `/api/documents/upload`          Upload and process
                                                           documents

  POST                    `/api/query`                     Ask a question about
                                                           document content

  DELETE                  `/api/documents/{document_id}`   Delete a document
  --------------------------------------------------------------------------------

Check `/docs` for the current request schemas, response models and
complete route list.

## Testing

From the `backend` directory:

``` powershell
pytest
```

Verbose mode:

``` powershell
pytest -v
```

Recommended manual checks:

-   Register and log in using a test account.
-   Upload a text-based PDF.
-   Upload a scanned PDF and verify OCR behavior.
-   Ask a question answered by the document.
-   Ask a question whose answer is absent and verify the no-answer
    behavior.
-   Verify ordinary users cannot access another user's documents.
-   Verify admin permissions with an admin account.
-   Delete a test document and confirm the UI and storage reflect the
    deletion.
-   Run model comparison and review outputs and timings.

## Data storage and privacy

Runtime data is kept outside the source repository:

``` text
data/
├── rag_system.db
├── chroma/
├── uploads/
├── models/
└── logs/
```

This directory may contain private documents, extracted text, vector
data, model weights, logs and account records. **Do not commit it to
GitHub.**

Local inference does not by itself guarantee complete privacy. Review
logs, access controls, file permissions, backups, retention and external
integrations before processing confidential information.

## Security checklist before deployment

-   Set a unique, strong JWT signing secret through environment
    configuration.
-   Never commit `.env`, database files, uploads, model weights or user
    data.
-   Keep password hashing enabled; never store plaintext passwords.
-   Restrict CORS to trusted frontend origins.
-   Enforce file type, file size and upload limits.
-   Validate filenames and document metadata.
-   Enforce document ownership for retrieval, listing and deletion,
    except explicitly authorized admin actions.
-   Protect admin creation and remove development credentials.
-   Use HTTPS and production server settings outside localhost.
-   Avoid exposing stack traces or secrets to clients.
-   Review deletion consistency across SQLite, uploaded files and
    ChromaDB.

## Known limitations

-   Answer quality depends on document extraction and retrieval quality.
-   Semantic scores are estimates, not factual verification.
-   CPU inference can be slower than GPU inference.
-   GPU inference depends on driver/runtime compatibility and available
    VRAM.
-   Initial embedding-model download requires internet access unless the
    model is already present.
-   Screenshots show a development interface and example run, not
    production certification.

## Troubleshooting

### Ollama model missing

``` powershell
ollama list
ollama pull llama3.2:3b
```

### Ollama GPU/CUDA runner failure

Test the model directly:

``` powershell
ollama run llama3.2:3b
```

If GPU execution fails on a low-VRAM machine, test CPU inference through
LangChain:

``` python
ChatOllama(
    model="llama3.2:3b",
    temperature=0.0,
    num_ctx=2048,
    num_gpu=0,
)
```

Check `ollama ps` to see whether the model is using CPU or GPU.

### Embedding model not found

Check that this directory exists:

``` text
data/models/bge-small-en-v1.5
```

If missing, repeat the download command in the installation section.

### Frontend dependencies missing

``` powershell
cd frontend
npm install
npm run dev
```

### Port already in use

Stop the existing server process or configure a different port and
update the frontend API configuration accordingly.

## Roadmap

Potential future enhancements:

-   Streaming responses.
-   Retrieval evaluation using a curated question-answer dataset.
-   Page-number citations and highlighted supporting passages.
-   Configurable chunking and retrieval parameters.
-   Admin audit logs and usage analytics.
-   Stronger multilingual OCR.
-   Automated tests for authentication, document isolation and deletion
    consistency.
-   Containerized deployment and production configuration.
-   Improved GPU resource management and repeatable inference
    benchmarks.

## Contributing

1.  Fork the repository.
2.  Create a feature branch.
3.  Keep changes focused and add tests where appropriate.
4.  Run backend tests and verify the frontend.
5.  Submit a pull request with a clear description and screenshots for
    UI changes.

## License

No license has been specified. Add a `LICENSE` file before presenting
the repository as open source. Without a license, standard copyright
restrictions apply.

## Author

**Tejas Pawar**\
RAG System --- Intelligent PDF Analysis with Local AI.

------------------------------------------------------------------------

*Prepared for the current local-development architecture. Verify
commands, environment variables, API schemas and repository paths
against the final source before publishing.*
