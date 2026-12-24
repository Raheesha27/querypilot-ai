from fastapi import FastAPI, File, HTTPException, UploadFile

from app.agent.graph import review_report, run_agent
from app.ingestion.pdf_loader import extract_pages
from app.rag.store import add_document, search

app = FastAPI(title="QueryPilot AI")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/documents")
def upload_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are allowed")
    try:
        pages = extract_pages(file.file.read())
    except Exception:
        raise HTTPException(400, "Could not read this PDF")
    chunk_count = add_document(file.filename, pages)
    if chunk_count == 0:
        raise HTTPException(400, "No text found in this PDF")
    return {
        "filename": file.filename,
        "page_count": len(pages),
        "chunk_count": chunk_count,
    }


@app.get("/search")
def search_documents(q: str):
    return search(q)


@app.post("/chat")
def chat(question: str):
    try:
        return run_agent(question)
    except Exception as error:
        print("Chat failed:", repr(error))
        raise HTTPException(503, "The request failed. Please try again.")

@app.post("/reports/{approval_id}/review")
def review(approval_id: str, approve: bool):
    result = review_report(approval_id, approve)
    if result is None:
        raise HTTPException(404, "No pending report with that ID")
    return result