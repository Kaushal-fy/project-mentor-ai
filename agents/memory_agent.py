"""Memory agent integrating with OpenSearch for Project Mentor AI.

Stores and retrieves conversational memory. If OpenSearch isn't configured
or available, the agent will indicate memory is disabled.
"""
from utils.helpers import tool, get_opensearch_client
from typing import Dict, List
import os
import json


INDEX_NAME = os.getenv("PMAI_MEMORY_INDEX", "project_mentor_memory")


@tool
def memory_agent(action: str, payload: dict) -> Dict[str, object]:
    """Store or retrieve memories.

    Actions supported:
    - 'store' with payload {'user': str, 'message': str}
    - 'query' with payload {'query': str}

    Returns a dict with keys depending on action.
    """
    client = get_opensearch_client()
    if client is None:
        return {"error": "OpenSearch not configured or unavailable"}

    if action == "store":
        doc = {"user": payload.get("user"), "message": payload.get("message")}
        try:
            resp = client.index(index=INDEX_NAME, body=doc)
            return {"result": resp}
        except Exception as e:
            return {"error": str(e)}

    elif action == "query":
        q = payload.get("query")
        try:
            body = {"query": {"match": {"message": q}}}
            resp = client.search(index=INDEX_NAME, body=body)
            hits = resp.get("hits", {}).get("hits", [])
            results: List[str] = [h.get("_source", {}).get("message", "") for h in hits]
            return {"results": results}
        except Exception as e:
            return {"error": str(e)}

    else:
        return {"error": "unknown action"}
