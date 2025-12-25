"""Meta agent orchestrates routing between specialized agents, memory, and KB.

The meta agent decides which specialized agent to call based on simple
heuristics and user toggles. It also handles storing/retrieving memory via
the memory agent and delegating unknown queries to the KB agent.
"""
from utils.helpers import tool
from typing import Dict, Any, Optional
from . import (
    math_agent,
    cs_agent,
    language_agent,
    english_agent,
    general_agent,
    memory_agent,
    kb_agent,
    workflow_agent,
)
import re


@tool
def meta_agent(query: str, options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Route `query` to appropriate agent.

    Options can include:
        math_enabled      : bool - use math agent
        cs_enabled        : bool - use CS/programming agent
        language_enabled  : bool - use language/translation agent
        english_enabled   : bool - use English/writing agent
        general_enabled   : bool - use general agent
        memory_enabled    : bool - use memory agent (OpenSearch)
        kb_enabled        : bool - use KB agent (Bedrock)
        bedrock_model     : str  - model ID to use with Bedrock
        memory_query      : str  - optional memory lookup query
    """
    opt = options or {}
    lowered = query.lower()

    # --- Language / translation heuristics ---
    if "translate" in lowered:
        if opt.get("language_enabled", True):
            return language_agent.language_agent(query)

    # --- Math heuristics ---
    if re.search(r'\d+[\+\-\*/]\d+', query):
        if opt.get("math_enabled", True):
            return math_agent.math_agent(query)

    if any(word in lowered for word in ["solve", "calculate", "integral", "derivative"]):
        if opt.get("math_enabled", True):
            return math_agent.math_agent(query)

    # --- Code / script / DevOps heuristics ---
    if any(word in lowered for word in ["write", "generate"]) and any(word in lowered for word in ["script", "code"]):
        if opt.get("kb_enabled", True):
            return kb_agent.kb_agent(query, model_id=opt.get("bedrock_model"))
        else:
            return general_agent.general_agent(query)

    if any(word in lowered for word in ["code", "python", "program", "compile", "terraform", "aws", "ec2", "lambda"]):
        if opt.get("cs_enabled", True):
            # Always use KB agent / Bedrock for code-related queries
            if opt.get("kb_enabled", True):
                model = opt.get("bedrock_model")
                return kb_agent.kb_agent(query, model_id=model)
            else:
                return general_agent.general_agent(query)

    # --- Memory retrieval ---
    if opt.get("memory_query"):
        mem_resp = memory_agent.memory_agent("query", {"query": opt.get("memory_query")})
        return {"memory": mem_resp}

    # --- KB fallback for general queries ---
    if opt.get("kb_enabled", True):
        model = opt.get("bedrock_model")
        return kb_agent.kb_agent(query, model_id=model)

    # --- Final fallback to general agent ---
    return general_agent.general_agent(query)
