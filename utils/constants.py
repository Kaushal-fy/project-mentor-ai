"""Constants and environment variable keys for Project Mentor AI.

Placeholders for model IDs and environment variable names.
Users should set these environment variables in their environment or Docker runtime.
"""
from typing import List

# Environment variable names
AWS_REGION = "AWS_REGION"
AWS_ACCESS_KEY_ID = "AWS_ACCESS_KEY_ID"
AWS_SECRET_ACCESS_KEY = "AWS_SECRET_ACCESS_KEY"
AWS_SESSION_TOKEN = "AWS_SESSION_TOKEN"
BEDROCK_MODEL = "BEDROCK_MODEL"

OPENSEARCH_HOST = "OPENSEARCH_HOST"
OPENSEARCH_USER = "OPENSEARCH_USER"
OPENSEARCH_PASS = "OPENSEARCH_PASS"

# Default Bedrock model options (user can override)
DEFAULT_BEDROCK_MODELS: List[str] = [
    "anthropic.claude-3-haiku-20240307-v1:0",
    "anthropic.claude-3-sonnet-20240229-v1:0",
    "amazon.titan-text-express-v1",
    "ai21.j2-mid-v1",
]

STREAMLIT_PORT = 8501
FASTAPI_PORT = 8080
