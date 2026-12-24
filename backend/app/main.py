from fastapi import FastAPI, File, HTTPException, UploadFile

from app.ingestion.pdf_loader import extract_pages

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
    return {
        "filename": file.filename,
        "page_count": len(pages),
        "preview": pages[0]["text"][:300],
    }