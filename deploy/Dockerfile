# Northpeak Assist: deployable container (chatbot + local model), for Hugging Face Spaces (Docker)
FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates zstd \
    && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL https://ollama.com/install.sh | sh

# Hugging Face Spaces runs containers as user 1000
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    OLLAMA_MODELS=/home/user/ollama-models \
    HF_HOME=/home/user/hf-cache \
    MODEL=llama3.2:3b
WORKDIR /home/user/app

# CPU-only PyTorch keeps the image much smaller
RUN pip install --no-cache-dir --user torch --index-url https://download.pytorch.org/whl/cpu
COPY --chown=user requirements-deploy.txt .
RUN pip install --no-cache-dir --user -r requirements-deploy.txt

# Download the small model into the image, so startup is faster
RUN (ollama serve > /tmp/ollama.log 2>&1 &) && sleep 10 && ollama pull llama3.2:3b

COPY --chown=user . .
EXPOSE 7860
CMD ["bash", "start.sh"]
