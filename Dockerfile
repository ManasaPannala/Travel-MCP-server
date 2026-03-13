FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY . .

# Default: SSE transport so it's reachable from other containers / LangGraph agents
EXPOSE 8000

CMD ["python", "server.py", "--transport", "sse", "--port", "8000"]
