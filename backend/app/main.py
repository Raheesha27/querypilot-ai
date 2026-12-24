from fastapi import FastAPI

app = FastAPI(title="QueryPilot AI")

@app.get("/health")
def health():
    return {"status": "ok"}