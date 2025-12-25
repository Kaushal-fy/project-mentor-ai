"""Knowledge Base (KB) agent integrating with Amazon Bedrock.

This agent will forward queries to Bedrock when a local answer isn't available.
Ensure AWS credentials and `BEDROCK_MODEL` environment variable are set.
"""
from utils.helpers import tool, call_bedrock
import os
from typing import Dict


@tool
def kb_agent(query: str, model_id: str | None = None) -> Dict[str, str]:
    """Query Bedrock-based knowledge base.

    Args:
        query: The user query.
        model_id: Optional model override; else use `BEDROCK_MODEL` env var.
    """
    model = model_id or os.getenv("BEDROCK_MODEL")
    if not model:
        return {"answer": "No Bedrock model configured. Set BEDROCK_MODEL env var."}
    prompt = f"Answer concisely: {query}"
    resp = call_bedrock(model, prompt)
    return {"answer": resp}
