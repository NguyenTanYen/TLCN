FROM node:22-alpine AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app/backend
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-vie \
      libreoffice-core libreoffice-writer libreoffice-impress fonts-liberation fonts-dejavu-core fonts-noto-core \
    && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.txt backend/requirements-semantic.txt ./
RUN pip install --no-cache-dir -r requirements.txt
ARG SEMANTIC=1
RUN if [ "$SEMANTIC" = "1" ]; then pip install --no-cache-dir -r requirements-semantic.txt \
      --extra-index-url https://download.pytorch.org/whl/cpu; fi
RUN useradd --create-home --uid 10001 appuser && chown appuser:appuser /app/backend
COPY --chown=appuser:appuser database /app/database
COPY --chown=appuser:appuser backend /app/backend
COPY --chown=appuser:appuser --from=web /web/dist /app/frontend/dist
USER appuser
EXPOSE 8000
CMD ["sh", "-c", "python -m app.cli bootstrap && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
