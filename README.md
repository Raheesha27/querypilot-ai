# QueryPilot AI

An agentic RAG app that answers questions from PDFs with page citations and saves AI reports only after human approval.

## Features
- PDF upload and semantic search
- Cited answers and detailed reports
- LangGraph agent that checks the evidence before answering
- Approve or reject a report before it is saved

## Architecture
```mermaid
flowchart TD
  A[PDF] --> B[Chunks and embeddings] --> C[(Qdrant)]
  Q[Question or report request] --> D[Retrieve pages]
  C --> D
  D --> E{Relevant?}
  E -- No --> F[Not found]
  E -- Yes --> G[Gemini]
  G -- Question --> H[Cited answer]
  G -- Report --> I{Approved?}
  I -- Yes --> J[(PostgreSQL)]
  I -- No --> K[Discarded]
```

## Tech Stack
- **Backend:** Python, FastAPI
- **AI:** Gemini, LangGraph, LangChain, Sentence Transformers
- **Data:** Qdrant, PostgreSQL
- **Frontend:** React, TypeScript, Vite
- **DevOps and testing:** Docker, GitHub Actions, Pytest

## Run Locally
You need Docker Desktop, Node.js and a Gemini API key.

1. Create `backend/.env` with `GOOGLE_API_KEY=your_key`
2. Create `.env` in the root folder with `POSTGRES_PASSWORD=your_password`
3. Run `docker compose up -d --build`
4. Run `cd frontend`, `npm install`, then `npm run dev`
5. Open http://localhost:5173

## Testing and Evaluation
- 6 API tests, run automatically with GitHub Actions
- Retrieval: the expected page was in the top 4 results for 15/15 questions on one 11-page PDF. This does not measure answer accuracy.

## Limitations
- Scanned PDFs are not supported
- Pending reports are lost if the server restarts
- Saved reports can't be viewed in the UI yet