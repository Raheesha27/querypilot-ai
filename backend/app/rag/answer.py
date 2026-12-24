from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.rag.store import search

load_dotenv()
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", timeout=120, max_retries=2)


def answer_question(question):
    chunks = search(question)
    context = "\n\n".join(
        f"[{c['file']}, page {c['page']}]\n{c['text']}" for c in chunks
    )
    prompt = (
        "Answer using only the context below. Cite each fact as [file, page]. "
        "If the answer isn't there, say you couldn't find it.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    return {"answer": llm.invoke(prompt).text}