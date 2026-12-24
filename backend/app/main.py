from fastapi import FastAPI, File, HTTPException, UploadFile

from app.ingestion.pdf_loader import extract_pages
from app.rag.store import add_document, search
from app.rag.answer import answer_question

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
        raise HTTPException(400, "No text found. Scanned PDFs aren't supported yet")

    return {
        "filename": file.filename,
        "page_count": len(pages),
        "chunk_count": chunk_count,
        "preview": pages[0]["text"][:300],
    }


@app.get("/search")
def search_documents(q: str):
    return search(q)

@app.post("/chat")
def chat(question: str):
    try:
        return answer_question(question)
    except Exception as error:
        print("Chat failed:", repr(error))
        raise HTTPException(503, "The AI service is unavailable. Please try again.")