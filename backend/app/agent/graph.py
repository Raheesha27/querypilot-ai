from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.rag.answer import llm
from app.rag.store import search


class State(TypedDict):
    question: str
    intent: str
    chunks: list
    answer: str


def context(state):
    return "\n\n".join(
        f"[{c['file']}, page {c['page']}]\n{c['text']}" for c in state["chunks"]
    )


def classify(state):
    is_report = "report" in state["question"].lower()
    return {"intent": "report" if is_report else "question"}


def retrieve(state):
    limit = 12 if state["intent"] == "report" else 4
    return {"chunks": search(state["question"], limit=limit)}


def check_evidence(state):
    reply = llm.invoke(
        "Is the context relevant to the topic of the request, even if it only "
        "covers part of it? Reply YES or NO.\n\n"
        f"Context:\n{context(state)}\n\nRequest: {state['question']}"
    ).text
    return "generate" if reply.strip().upper().startswith("YES") else "not_found"


def generate(state):
    task = (
        "Write a short report with headings."
        if state["intent"] == "report"
        else "Answer the question."
    )
    prompt = (
        f"{task} Use only the context and cite facts as [file, page].\n\n"
        f"Context:\n{context(state)}\n\nRequest: {state['question']}"
    )
    return {"answer": llm.invoke(prompt).text}


def not_found(state):
    return {"answer": "I couldn't find that in the uploaded documents."}


builder = StateGraph(State)
builder.add_node("classify", classify)
builder.add_node("retrieve", retrieve)
builder.add_node("generate", generate)
builder.add_node("not_found", not_found)
builder.add_edge(START, "classify")
builder.add_edge("classify", "retrieve")
builder.add_conditional_edges("retrieve", check_evidence, ["generate", "not_found"])
builder.add_edge("generate", END)
builder.add_edge("not_found", END)
agent = builder.compile()


def run_agent(question):
    result = agent.invoke({"question": question})
    return {"intent": result["intent"], "answer": result["answer"]}