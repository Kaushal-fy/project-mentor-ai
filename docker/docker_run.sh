#!/usr/bin/env bash
# Helper script to run the Project Mentor AI container locally.
# Usage:
#   bash docker_run.sh
# Set required env vars before running or modify the script to include them.

IMAGE_NAME=project_mentor_ai:latest

docker build --platform linux/arm64 -t ${IMAGE_NAME} -f docker/Dockerfile .

docker run --rm -it \
  -p 8501:8501 -p 8080:8080 \
  -e AWS_REGION=$AWS_REGION \
  -e AWS_ACCESS_KEY_ID=$AWS_ACCESS_KEY_ID \
  -e AWS_SECRET_ACCESS_KEY=$AWS_SECRET_ACCESS_KEY \
  -e OPENSEARCH_HOST=$OPENSEARCH_HOST \
  -e OPENSEARCH_USER=$OPENSEARCH_USER \
  -e OPENSEARCH_PASS=$OPENSEARCH_PASS \
  -e BEDROCK_MODEL=$BEDROCK_MODEL \
  ${IMAGE_NAME}
