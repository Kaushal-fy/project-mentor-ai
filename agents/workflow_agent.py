"""Workflow agent for Project Mentor AI.

Handles multi-step processes such as multi-part tasks or guided exercises.
This agent demonstrates splitting user workflows into steps and orchestrating
specialized agents (via import) when needed.
"""
from utils.helpers import tool
from typing import Dict, List

from . import math_agent, cs_agent, language_agent, english_agent, general_agent


@tool
def workflow_agent(task: str, steps: List[str] | None = None) -> Dict[str, object]:
    """Orchestrate a multi-step `task`.

    Args:
        task: Short description of the workflow.
        steps: Optional list of step prompts. If not provided, the agent will
               generate a small three-step plan (placeholder).

    Returns:
        A dict containing 'plan' and 'results' where results are outputs from
        delegated sub-agents.
    """
    if steps is None:
        steps = [
            f"Explain what {task} is",
            f"Show a simple example for {task}",
            f"Give exercises to practice {task}",
        ]

    results = []
    for s in steps:
        # simple heuristic delegation
        if "calculate" in s or "example" in s and "math" in task:
            r = math_agent.math_agent(s)
        elif "code" in s or "example" in s and "program" in task:
            r = cs_agent.cs_agent(s, mode="python")
        else:
            r = general_agent.general_agent(s)
        results.append({"step": s, "result": r})

    return {"plan": steps, "results": results}
