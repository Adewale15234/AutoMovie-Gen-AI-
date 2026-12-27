FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LLM_PROVIDER=ollama \
    OLLAMA_URL=http://host.docker.internal:11434/api/chat \
    OLLAMA_MODEL=llama3.2:3b \
    PORT=5000

# Install system dependencies for media/audio processing
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    espeak-ng \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Upgrade core build utilities and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip setuptools wheel \
    && pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY . .

# Ensure output and temp directories exist
RUN mkdir -p static static/temp

EXPOSE 5000

CMD ["python", "main.py"]