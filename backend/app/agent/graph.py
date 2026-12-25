from typing import TypedDict
from uuid import uuid4

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from app.db.reports import save_report
from app.rag.answer import llm
from app.rag.store import search_with_context

class State(TypedDict):
    question: str
    intent: str
    chunks: list
    answer: str
    status: str
    report_id: int


def context(state):
    return "\n\n".join(
        f"[{c['file']}, page {c['page']}]\n{c['text']}" for c in state["chunks"]
    )


def classify(state):
    is_report = "report" in state["question"].lower()
    return {"intent": "report" if is_report else "question"}


def retrieve(state):
    limit = 6 if state["intent"] == "report" else 4
    return {"chunks": search_with_context(state["question"], limit)}


def check_evidence(state):
    reply = llm.invoke(
        "Is the context relevant to the topic of the request, even if it only "
        "covers part of it? Reply YES or NO.\n\n"
        f"Context:\n{context(state)}\n\nRequest: {state['question']}"
    ).text
    return "generate" if reply.strip().upper().startswith("YES") else "not_found"


def generate(state):
    task = (
        "Write a detailed report with an introduction, several headed sections "
        "and a conclusion."
        if state["intent"] == "report"
        else "Answer in detail: give the direct answer first, then explain it "
        "with supporting points and examples."
    )
    prompt = (
        f"{task} Use only the context and cite facts as [file, page]. "
        "Don't add anything the context doesn't support.\n\n"
        f"Context:\n{context(state)}\n\nRequest: {state['question']}"
    )
    return {"answer": llm.invoke(prompt).text}


def not_found(state):
    return {"answer": "I couldn't find that in the uploaded documents."}


def after_generate(state):
    return "approval" if state["intent"] == "report" else END


def approval(state):
    if not interrupt("Approve this report?"):
        return {"status": "rejected"}
    report_id = save_report(state["question"], state["answer"])
    return {"status": "saved", "report_id": report_id}


builder = StateGraph(State)
for node in (classify, retrieve, generate, not_found, approval):
    builder.add_node(node.__name__, node)
builder.add_edge(START, "classify")
builder.add_edge("classify", "retrieve")
builder.add_conditional_edges("retrieve", check_evidence, ["generate", "not_found"])
builder.add_conditional_edges("generate", after_generate, ["approval", END])
builder.add_edge("not_found", END)
builder.add_edge("approval", END)
agent = builder.compile(checkpointer=InMemorySaver())


def run_agent(question):
    approval_id = str(uuid4())
    config = {"configurable": {"thread_id": approval_id}}
    result = agent.invoke({"question": question}, config)
    response = {"intent": result["intent"], "answer": result["answer"]}
    if "__interrupt__" in result:
        response.update(status="pending", approval_id=approval_id)
    return response


def review_report(approval_id, approve):
    config = {"configurable": {"thread_id": approval_id}}
    if not agent.get_state(config).next:
        return None
    result = agent.invoke(Command(resume=approve), config)
    return {"status": result["status"], "report_id": result.get("report_id")}