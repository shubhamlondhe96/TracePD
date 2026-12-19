FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TRACEPD_ENV=production \
    TRACEPD_ROOT=/app \
    PORT=8080

COPY pyproject.toml README.md ./
COPY src/ ./src/
COPY configs/ ./configs/
COPY scripts/ ./scripts/
COPY data/synthetic/ ./data/synthetic/
COPY models/ ./models/

RUN pip install --no-cache-dir -e . && python scripts/train_pd_model.py

EXPOSE 8080

CMD ["sh", "-c", "uvicorn tracepd.api.app:app --host 0.0.0.0 --port ${PORT:-8080}"]
