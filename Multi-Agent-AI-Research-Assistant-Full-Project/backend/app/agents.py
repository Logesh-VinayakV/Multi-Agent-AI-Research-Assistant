"""A small LangGraph workflow with planner, evidence researcher, writer and critic nodes."""
from typing import TypedDict
from langgraph.graph import StateGraph, END
from .rag import retrieve, chat

class ResearchState(TypedDict, total=False):
    question: str
    plan: list[str]
    evidence: list[dict]
    draft: str
    verification: str
    answer: str

def planner(state: ResearchState):
    plan = [
        "Identify the key concepts and sub-questions in the research request.",
        "Retrieve relevant passages from the uploaded research library.",
        "Synthesize findings and distinguish evidence from gaps.",
        "Check that claims are supported by retrieved sources."
    ]
    return {"plan": plan}

def researcher(state: ResearchState):
    evidence = retrieve(state["question"], limit=8)
    return {"evidence": evidence}

def writer(state: ResearchState):
    evidence = state.get("evidence", [])
    context = "\n\n".join(
        f"[Source {i+1}: {item['filename']}]\n{item['chunk_text']}"
        for i, item in enumerate(evidence)
    )
    if not context:
        return {"draft": "No matching source passages were found. Upload research documents first."}
    prompt = (
        f"Research question: {state['question']}\n\nEvidence from the user's library:\n{context}\n\n"
        "Write a structured research synthesis with an overview, key findings, disagreements or limitations, "
        "and a conclusion. Cite every factual claim using [Source N]. Do not invent citations or facts. "
        "Clearly identify information not established by the sources."
    )
    return {"draft": chat("You are a careful academic research synthesis assistant.", prompt)}

def critic(state: ResearchState):
    draft = state.get("draft", "")
    evidence = state.get("evidence", [])
    if not evidence:
        return {"verification": "Not verified: no source passages were retrieved.", "answer": draft}
    context = "\n".join(f"[Source {i+1}: {x['filename']}] {x['chunk_text']}" for i,x in enumerate(evidence))
    prompt = (
        f"Review this draft only against the evidence. Identify unsupported claims, missing citations, "
        f"and overstatements. If necessary, provide a corrected concise answer.\n\nDRAFT:\n{draft}\n\n"
        f"EVIDENCE:\n{context}"
    )
    review = chat("You are a skeptical academic fact-checking editor. Never add unsupported facts.", prompt)
    return {"verification": review, "answer": draft + "\n\n---\n**Evidence review**\n" + review}

graph = StateGraph(ResearchState)
graph.add_node("planner", planner)
graph.add_node("researcher", researcher)
graph.add_node("writer", writer)
graph.add_node("critic", critic)
graph.set_entry_point("planner")
graph.add_edge("planner", "researcher")
graph.add_edge("researcher", "writer")
graph.add_edge("writer", "critic")
graph.add_edge("critic", END)
research_graph = graph.compile()

def run_research(question: str, max_sources: int = 6) -> dict:
    # Graph currently retrieves up to eight passages for richer evidence coverage.
    result = research_graph.invoke({"question": question})
    return {
        "answer": result.get("answer", result.get("draft", "")),
        "plan": result.get("plan", []),
        "sources": result.get("evidence", [])[:max_sources],
        "verification": result.get("verification", "")
    }
