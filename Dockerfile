FROM python:3.11-slim

WORKDIR /app

# Install dependencies first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Fix Unicode output for LangServe on Windows/AWS
ENV PYTHONIOENCODING=utf-8

# Default port (overridden by AWS App Runner / Railway via PORT env var)
EXPOSE 8000

CMD uvicorn app.server:app --host 0.0.0.0 --port ${PORT:-8000}
