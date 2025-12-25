"""Math agent for Project Mentor AI.

Provides a calculator tool for solving math queries. Uses `calculator` tool
if available from Strands, otherwise falls back to a safe local evaluator.
"""
from utils.helpers import tool, safe_calculate
from typing import Dict
import re


def solve_linear_equation(equation: str) -> str:
    """Solve simple linear equation like '2x + 3 = 7' for x."""
    try:
        # Remove spaces
        eq = equation.replace(" ", "")
        if "=" not in eq:
            raise ValueError("No '=' found")
        left, right = eq.split("=", 1)
        # Assume left is ax + b, right is c
        # Simple: find coeff of x and constant
        match = re.match(r'(\d*)x([+\-]\d+)?', left)
        if not match:
            raise ValueError("Not a simple linear equation")
        a_str, b_str = match.groups()
        a = int(a_str) if a_str else 1
        b = int(b_str) if b_str else 0
        c = int(right)
        x = (c - b) / a
        return f"x = {x}"
    except Exception as e:
        return f"Could not solve: {e}"


@tool
def math_agent(query: str) -> Dict[str, str]:
    """Answer math-related queries.

    Args:
        query: The user's math question or expression.

    Returns:
        A dict with `answer` key containing the result or explanation.
    """
    lowered = query.lower()
    if "solve" in lowered:
        # Extract equation after "solve"
        idx = lowered.find("solve") + 5
        eq = query[idx:].strip()
        result = solve_linear_equation(eq)
        return {"answer": f"Solution: {result}"}
    # Very simple routing: if query looks like an expression, calculate
    expr = query.strip()
    # Attempt calculation
    try:
        result = safe_calculate(expr)
        return {"answer": f"Result: {result}"}
    except Exception as e:
        return {"answer": f"Math agent error: {e}"}

