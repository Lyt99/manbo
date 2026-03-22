# ── Stage 1: build the React frontend ────────────────────────────────────────
FROM node:20-alpine AS frontend-build

WORKDIR /app/frontend

# Node 20 ships Corepack — use it to run pnpm (no global npm install of pnpm)
RUN corepack enable && corepack prepare pnpm@9 --activate

COPY frontend/package.json frontend/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

COPY frontend/ ./
RUN pnpm run build
# Output: /app/frontend/dist/


# ── Stage 2: Python backend + pre-built frontend ──────────────────────────────
FROM python:3.12-slim AS runtime

# Install uv from the official distroless image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# Copy backend metadata first for layer caching, then source
COPY backend/pyproject.toml ./
COPY backend/src/ ./src/

# Install production dependencies into the system Python (no virtualenv needed
# in a single-purpose container). UV_SYSTEM_PYTHON skips venv creation.
RUN UV_SYSTEM_PYTHON=1 uv pip install --no-cache .

# Copy the pre-built frontend where main.py expects it: /app/static/
COPY --from=frontend-build /app/frontend/dist/ ./static/

# Create a non-root user and prepare the data directory
RUN useradd --system --no-create-home appuser \
 && mkdir -p /data \
 && chown appuser /data

VOLUME /data

ENV DATA_DIR=/data
ENV STATIC_DIR=/app/static

EXPOSE 8000

USER appuser

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
