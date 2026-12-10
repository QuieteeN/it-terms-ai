
# IT Terms AI - FastAPI with local CPU embeddings

FROM python:3.12-slim AS builder

WORKDIR /build

RUN python -m venv /opt/venv

ENV PATH=/opt/venv/bin:$PATH

COPY requirements-api.txt ./

# Install CPU-only PyTorch first
RUN pip install --no-cache-dir \
    --index-url https://download.pytorch.org/whl/cpu \
    "torch>=2.6,<3"

# Install the remaining API dependencies
RUN pip install --no-cache-dir -r requirements-api.txt


FROM python:3.12-slim AS runtime

ENV PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HF_HOME=/home/appuser/.cache/huggingface \
    TOKENIZERS_PARALLELISM=false \
    OMP_NUM_THREADS=2

COPY --from=builder /opt/venv /opt/venv

WORKDIR /app

COPY backend ./backend
COPY scripts ./scripts
COPY data ./data

RUN useradd -u 10001 -m appuser \
    && mkdir -p /app/logs "$HF_HOME" \
    && chown -R appuser:appuser /app /home/appuser

USER appuser

EXPOSE 8000

CMD ["uvicorn", "backend.api.main:app", \
     "--host", "0.0.0.0", "--port", "8000"]
