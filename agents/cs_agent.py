"""Computer Science agent for Project Mentor AI.

Provides capabilities to execute Python snippets and shell commands for
educational demonstration. These are potentially unsafe; the agent includes
docstrings and warnings.
"""
from utils.helpers import tool, run_python_repl, run_shell
from typing import Dict


@tool
def cs_agent(query: str, mode: str = "python") -> Dict[str, str]:
    """Handle programming and CS queries.

    Args:
        query: The code snippet or instruction.
        mode: Either 'python' or 'shell'.

    Returns:
        dict with `answer`: output or explanation.
    """
    if mode == "python":
        out = run_python_repl(query)
        return {"answer": out}
    elif mode == "shell":
        out = run_shell(query)
        return {"answer": out}
    else:
        return {"answer": f"Unknown mode: {mode}. Use 'python' or 'shell'."}
