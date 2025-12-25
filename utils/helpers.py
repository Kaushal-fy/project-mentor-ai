"""Helper utilities for Project Mentor AI.

This file provides:
- compatibility shim for a `@tool` decorator (tries to import Strands' decorator,
  otherwise provides a no-op decorator so the project is importable)
- simple safe calculator fallback
- wrappers for Bedrock (boto3) calls
- OpenSearch client helper

Fill AWS/OpenSearch credentials via environment variables; see README or
Docker run script for examples.
"""
from __future__ import annotations

import os
import json
import subprocess
import logging
from functools import wraps
from typing import Callable, Optional

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def get_tool_decorator():
    """Attempt to import a `tool` decorator from common Strands package names.

    If the real decorator is not available, return a no-op decorator so code
    remains importable for local testing.
    """
    candidates = [
        ("strands", "tool"),
        ("strands_agents", "tool"),
        ("strands.agents", "tool"),
        ("strands_agents.tools", "tool"),
    ]
    for module_name, attr in candidates:
        try:
            module = __import__(module_name, fromlist=[attr])
            tool = getattr(module, attr)
            logger.info("Using tool decorator from %s", module_name)
            return tool
        except Exception:
            continue

    # Fallback no-op decorator
    def tool(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)

        return wrapper

    logger.warning("Strands tool decorator not found; using no-op fallback.")
    return tool


tool = get_tool_decorator()


def safe_calculate(expression: str) -> str:
    """Evaluate a math expression in a constrained environment.

    This is a lightweight fallback if a designated `calculator` tool isn't
    available. It only allows simple arithmetic and math functions.
    """
    allowed_names = {
        "abs": abs,
        "round": round,
        "min": min,
        "max": max,
    }
    try:
        # Only allow digits, operators, parentheses, and math names
        code = compile(expression, "<string>", "eval")
        for name in code.co_names:
            if name not in allowed_names:
                raise NameError(f"Use of '{name}' not allowed in safe_calculate")
        result = eval(code, {"__builtins__": {}}, allowed_names)
        return str(result)
    except Exception as e:
        logger.exception("Calculator error")
        return f"Calculation error: {e}"


def run_python_repl(code: str) -> str:
    """Run a snippet of Python code and capture stdout/stderr.

    WARNING: This runs arbitrary code — only for trusted environments.
    """
    try:
        # Create a temporary subprocess to run python -c
        proc = subprocess.run(["python3", "-c", code], capture_output=True, text=True, timeout=10)
        out = proc.stdout.strip()
        err = proc.stderr.strip()
        if err:
            return f"ERROR:\n{err}"
        return out or "(no output)"
    except Exception as e:
        logger.exception("python_repl failed")
        return f"python_repl error: {e}"


def run_shell(command: str) -> str:
    """Run a shell command and return output.

    WARNING: This runs arbitrary shell commands — only for trusted environments.
    """
    try:
        proc = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=20)
        out = proc.stdout.strip()
        err = proc.stderr.strip()
        if proc.returncode != 0:
            return f"SHELL_ERROR:\n{err}"
        return out or "(no output)"
    except Exception as e:
        logger.exception("shell command failed")
        return f"shell error: {e}"


def get_bedrock_client():
    """Create a boto3 Bedrock runtime client.

    Users must configure AWS credentials via environment variables or IAM.
    """
    try:
        import boto3

        # Service name may be 'bedrock-runtime' or 'bedrock' depending on SDK version.
        for svc in ("bedrock-runtime", "bedrock"):
            try:
                client = boto3.client(svc, region_name=os.getenv("AWS_REGION"))
                return client
            except Exception:
                continue
        # Fallback to generic client
        return boto3.client("bedrock-runtime", region_name=os.getenv("AWS_REGION"))
    except Exception as e:
        logger.exception("Failed to create Bedrock client")
        raise


def call_bedrock(model_id: str, prompt: str, max_tokens: int = 1024) -> str:
    """Call Bedrock to generate a response for `prompt` using `model_id`.

    Returns the model output as string. Exceptions bubble up after being logged.
    """
    try:
        client = get_bedrock_client()
        body = None
        if model_id.startswith("amazon.titan"):
            body = json.dumps({"inputText": prompt}).encode('utf-8')
        elif model_id.startswith("anthropic.claude-3"):
            body = json.dumps({
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
                "anthropic_version": "bedrock-2023-05-31"
            }).encode('utf-8')
        elif model_id.startswith("anthropic.claude"):
            body = json.dumps({
                "prompt": f"\n\nHuman: {prompt}\n\nAssistant:",
                "max_tokens_to_sample": max_tokens
            }).encode('utf-8')
        elif model_id.startswith("ai21"):
            body = json.dumps({"prompt": prompt, "maxTokens": max_tokens}).encode('utf-8')
        else:
            # Default, assume Titan format
            body = json.dumps({"inputText": prompt}).encode('utf-8')

        response = client.invoke_model(modelId=model_id, body=body)
        response_body = json.loads(response['body'].read())
        if model_id.startswith("amazon.titan"):
            return response_body.get('results', [{}])[0].get('outputText', 'No output')
        elif model_id.startswith("anthropic.claude-3"):
            return response_body.get('content', [{}])[0].get('text', 'No output')
        elif model_id.startswith("anthropic.claude"):
            return response_body.get('completion', 'No output')
        elif model_id.startswith("ai21"):
            return response_body.get('completions', [{}])[0].get('data', {}).get('text', 'No output')
        else:
            return str(response_body)
    except Exception as e:
        logger.exception("Bedrock call failed")
        return f"Bedrock error: {e}"


def get_opensearch_client() -> Optional[object]:
    """Return an OpenSearch client if environment is configured, else None.

    Expects `OPENSEARCH_HOST`, optionally `OPENSEARCH_USER` and `OPENSEARCH_PASS`.
    """
    try:
        from opensearchpy import OpenSearch, RequestsHttpConnection
        from requests.auth import HTTPBasicAuth

        host = os.getenv("OPENSEARCH_HOST")
        if not host:
            logger.info("OPENSEARCH_HOST not set; OpenSearch disabled")
            return None
        user = os.getenv("OPENSEARCH_USER")
        password = os.getenv("OPENSEARCH_PASS")
        if user and password:
            client = OpenSearch(
                [host],
                http_auth=(user, password),
                use_ssl=True,
                verify_certs=False,
                connection_class=RequestsHttpConnection,
            )
        else:
            client = OpenSearch([host], use_ssl=True, verify_certs=False)
        return client
    except Exception:
        logger.exception("Failed to create OpenSearch client")
        return None
