# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

GospelGPT is a RAG (Retrieval Augmented Generation) based question-answering system for biblical sermons and commentaries. It uses local Ollama models for privacy-preserving AI interactions.

**Tech Stack:**
- Backend: FastAPI + LangChain + ChromaDB + Ollama
- Frontend: React + Vite
- LLM: qwen2.5:7b (via Ollama)
- Embeddings: nomic-embed-text (via Ollama)

## Development Commands

### Backend

```bash
# Install dependencies
cd backend
pip3 install -r requirements.txt

# Start backend server (port 8000)
python3 app.py

# Or use the startup script
./start-backend.sh
```

### Frontend

```bash
# Install dependencies
cd frontend
npm install

# Start dev server (port 3000)
npm run dev

# Build for production
npm run build

# Or use the startup script
./start-frontend.sh
```

### Prerequisites
- Ensure Ollama is running: `ollama serve`
- Verify models are available: `ollama list` (should show qwen2.5:7b and nomic-embed-text)

## Architecture Overview

### Backend (FastAPI)

**Core Modules:**

1. **document_processor.py**: Handles multiple document formats
   - Supported formats: EPUB, PDF, DOCX, DOC, Markdown (.md, .markdown), TXT
   - Extracts text from documents in docs/ directory
   - Uses RecursiveCharacterTextSplitter (chunk_size=1000, overlap=200)
   - Optimized for Chinese text with custom separators
   - Creates LangChain Document objects with metadata
   - DOCX: Uses python-docx library (paragraphs + tables)
   - Markdown: Direct UTF-8 reading with GBK fallback
   - TXT: Auto-detects encoding (UTF-8, GBK, GB2312, UTF-16, Latin-1)
   - DOC: Optional textract support (requires system dependencies)

2. **vector_store.py**: ChromaDB vector database management
   - Persistent storage in backend/chroma_db/
   - Uses OllamaEmbeddings with nomic-embed-text model
   - Collection name: "gospel_documents"
   - Provides similarity_search for retrieval

3. **rag_engine.py**: RAG pipeline implementation
   - Integrates vector search with LLM
   - Uses ChatOllama with qwen2.5:7b
   - Async streaming response support
   - Custom prompt template optimized for Chinese biblical content
   - **Enhanced features**: Reranking, query decomposition, deduplication
   - Retrieves top-k=8 docs, then reranks to top-4

**Enhancement Modules (New):**

4. **reranker.py**: Document reranking
   - Scores documents by relevance to query
   - Combines keyword matching, term frequency, and question type analysis
   - Ensures most relevant results appear first
   - Optional CrossEncoder support for advanced reranking

5. **query_decomposer.py**: Complex question decomposition
   - Detects complex multi-part questions
   - Automatically splits into 2-4 sub-questions
   - Each sub-question answered separately
   - Results merged into comprehensive response

6. **deduplicator.py**: Result deduplication
   - Removes exact duplicates
   - Filters highly similar documents (>85% similarity)
   - Merges adjacent chunks from same source
   - Prevents redundant information

7. **app.py**: FastAPI application
   - CORS enabled for frontend access
   - Key endpoints:
     - POST /api/index-documents: Index all docs
     - POST /api/chat: Streaming chat interface
     - GET /api/stats: Get indexing status
     - GET /api/health: Health check

**Data Flow:**
1. User submits question via frontend
2. Question embedded using nomic-embed-text
3. ChromaDB returns top-4 similar document chunks
4. Chunks + question formatted into prompt
5. qwen2.5:7b generates streaming response
6. Response streamed back to frontend

### Frontend (React + Vite)

**Components:**

1. **App.jsx**: Main application container
   - Handles document indexing workflow
   - Shows setup wizard if not indexed
   - Displays indexing status and document count
   - Manages error states

2. **ChatInterface.jsx**: Chat UI component
   - Message history display
   - Streaming response rendering
   - Auto-scroll to latest message
   - Example questions for new users
   - Typing indicator during generation

**API Integration:**
- Vite proxy configured: /api → http://localhost:8000
- Uses native fetch API for streaming responses
- Axios for non-streaming requests

## Key Implementation Details

### RAG Configuration

**Text Chunking:**
- chunk_size: 1000 characters
- chunk_overlap: 200 characters
- Separators optimized for Chinese: `["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""]`

**Retrieval:**
- top_k: 4 document chunks per query
- Balances context richness with token limits

**Prompt Template:**
```
System: You are a biblical sermon assistant...
Context: {retrieved_chunks}
Human: {user_question}
```

### Vector Database

- **Storage**: Persistent ChromaDB in backend/chroma_db/
- **Embeddings**: 768-dim vectors from nomic-embed-text
- **Collection**: Single collection "gospel_documents"
- **Metadata**: Tracks source file, chunk_id, total_chunks

### Document Processing

Supported formats: EPUB, PDF
- EPUB: ebooklib + BeautifulSoup for HTML parsing
- PDF: pypdf for text extraction
- Automatic text cleaning (whitespace, empty lines)
- Preserves document structure in metadata

## Common Development Tasks

### Adding New Document Formats

Edit `backend/document_processor.py`:
1. Add new extraction method
2. Update `process_document()` to handle new extension
3. Maintain same Document output format

### Modifying RAG Parameters

Edit `backend/rag_engine.py`:
- Adjust `k` parameter in `generate_response()` for more/fewer chunks
- Modify `temperature` in ChatOllama for response creativity
- Update prompt_template for different instruction style

### Changing UI Theme

Edit `frontend/src/components/ChatInterface.css` and `frontend/src/App.css`:
- Main gradient: `linear-gradient(135deg, #667eea 0%, #764ba2 100%)`
- Message colors, borders, shadows defined in CSS variables

## Important Patterns

1. **Streaming Responses**: Backend uses async generators, frontend uses ReadableStream
2. **Error Handling**: All API errors bubble up to UI with user-friendly messages
3. **Lazy Loading**: Vector store only initialized on first use
4. **Metadata Tracking**: All chunks preserve source document information

## File Organization

```
gospelgpt/
├── backend/               # FastAPI backend
│   ├── app.py            # Main application
│   ├── rag_engine.py     # RAG logic
│   ├── vector_store.py   # Vector DB
│   ├── document_processor.py  # Doc parsing
│   ├── requirements.txt  # Python deps
│   └── chroma_db/        # Persistent storage (gitignored)
├── frontend/             # React frontend
│   ├── src/
│   │   ├── App.jsx       # Main component
│   │   ├── components/
│   │   │   └── ChatInterface.jsx
│   │   ├── main.jsx
│   │   └── *.css
│   ├── package.json
│   └── vite.config.js
├── docs/                 # Source documents (EPUB/PDF)
├── start-backend.sh      # Backend startup script
├── start-frontend.sh     # Frontend startup script
└── README.md             # User documentation
```
