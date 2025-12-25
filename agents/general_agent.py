"""General knowledge agent for Project Mentor AI.

Handles questions not covered by specialized agents by returning concise
knowledge or delegating to the KB agent when available.
"""
from utils.helpers import tool
from typing import Dict


@tool
def general_agent(query: str) -> Dict[str, str]:
    """Answer general knowledge queries with a short response.

    In a real deployment this could call a language model or knowledge base.
    """
    # Minimal local fallback
    answer = f"I can help with general questions. You asked: {query}"
    return {"answer": answer}
