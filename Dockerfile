# syntax=docker/dockerfile:1.4
FROM ghcr.io/astral-sh/uv:alpine

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen

# Install netcat for health checks
RUN apk add --no-cache netcat-openbsd

COPY / /app

# Set environment variables
ENV DB_HOST=db
ENV DB_PORT=5432

# Activate venv and run
# uv run main.py not used to ensure the venv is activated properly
CMD ["uv", "run", "main.py"]