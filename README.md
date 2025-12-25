# Project Mentor AI

Lightweight multi-agent educational application scaffold integrating Strands agents,
Amazon Bedrock, OpenSearch memory, and a Streamlit frontend.

Setup (local development):

1. Create a Python 3.12 venv and activate it.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Provide environment variables for AWS and OpenSearch:

```bash
export AWS_REGION=us-west-2
export AWS_ACCESS_KEY_ID=...
export AWS_SECRET_ACCESS_KEY=...
export OPENSEARCH_HOST=https://your-opensearch:9200
export OPENSEARCH_USER=admin
export OPENSEARCH_PASS=...
export BEDROCK_MODEL=amazon.titan-mini-instruct
```

4. Run Streamlit:

```bash
streamlit run app/app.py
```

Docker:

```bash
bash docker/docker_run.sh
```

Notes:
- This scaffold includes placeholders for Strands `@tool` decorator. If the
  `strands-agents` package isn't available, the code uses a no-op decorator
  so the project remains importable for development.
- Fill AWS/OpenSearch credentials before using KB or memory features.
