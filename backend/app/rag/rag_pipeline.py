# backend/app/rag/rag_pipeline.py
from typing import List, Dict
try:
    # Optional: only present if you created llm_adapter.py
    from .llm_adapter import summarize_with_llm
except Exception:
    summarize_with_llm = None  # graceful fallback if adapter not present

def rag_answer(question: str, contexts: List[Dict]) -> str:
    """Try LLM first (if available), else return stitched answer with citations."""
    if not contexts:
        return "I couldn't find relevant context in the current index."

    # 1) Try LLM synthesis (OpenAI or Ollama) if adapter is available
    if summarize_with_llm is not None:
        llm_text = summarize_with_llm(question, contexts)
        if llm_text:
            return llm_text

    # 2) Fallback: stitched summary with source + spans
    lines = [f"Question: {question}", "", "Top findings:"]
    for c in contexts:
        meta = c.get("metadata", {})
        src = meta.get("source", "unknown")
        note_id = meta.get("note_id")
        hadm_id = meta.get("hadm_id")
        category = meta.get("category")
        cs, ce = meta.get("char_start"), meta.get("char_end")

        head = f"- Source: {src}"
        if note_id: head += f" | note_id={note_id}"
        if hadm_id: head += f" | hadm_id={hadm_id}"
        if category: head += f" | category={category}"
        if cs is not None and ce is not None:
            head += f" | span={cs}:{ce}"

        lines.append(head)
        lines.append(f"  Snippet: {c['text'][:300]}")
    return "\n".join(lines)
