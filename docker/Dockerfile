FROM python:3.12-slim

WORKDIR /app

# Install system deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy application
COPY . /app

ENV STREAMLIT_PORT=8501
EXPOSE 8501
EXPOSE 8080

# Default command runs Streamlit app
CMD ["streamlit", "run", "app/app.py", "--server.port=8501", "--server.headless=true"]
