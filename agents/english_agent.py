"""English / writing agent for Project Mentor AI.

Handles grammar suggestions and basic writing improvements.
"""
from utils.helpers import tool
from typing import Dict


@tool
def english_agent(text: str) -> Dict[str, str]:
    """Provide grammar and writing suggestions for `text`.

    This is a lightweight local implementation. For production-grade edits
    integrate with a language model or editing API.
    """
    # Very simple heuristics: fix double spaces and trailing whitespace
    cleaned = " ".join(text.split())
    suggestions = []
    if cleaned != text:
        suggestions.append("Normalized whitespace")
    if text and text[0].islower():
        suggestions.append("Start sentences with a capital letter")
    if not suggestions:
        return {"answer": "No obvious grammar issues found.", "suggestions": []}
    return {"answer": "Suggestions: " + ", ".join(suggestions), "suggestions": suggestions}
