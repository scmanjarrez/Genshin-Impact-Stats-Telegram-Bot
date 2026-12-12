# syntax=docker/dockerfile:1

ARG PYTHON_VERSION=3.12

# ==========================================
# Base stage: runtime env, workdir and unprivileged user
# ==========================================
FROM python:${PYTHON_VERSION}-alpine AS base

ENV UV_PROJECT_ENVIRONMENT=/paimon-venv \
  UV_PYTHON=/usr/local/bin/python \
  UV_LINK_MODE=copy \
  UV_FROZEN=1 \
  UV_COMPILE_BYTECODE=1 \
  PATH="/paimon-venv/bin:$PATH" \
  PYTHONUNBUFFERED=1 \
  PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

RUN addgroup -S -g 1000 nonroot && \
  adduser -S -G nonroot -u 1000 nonroot

# ==========================================
# Builder stage: install dependencies and project into the venv
# ==========================================
FROM base AS builder

COPY --from=ghcr.io/astral-sh/uv:0.12.24 /uv /bin/uv

# Dependencies only (cached layer, independent of source changes)
RUN --mount=type=cache,target=/root/.cache/uv \
  --mount=type=bind,source=uv.lock,target=uv.lock \
  --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
  uv sync --no-install-project --no-dev

# Project itself (non-editable, so the venv is self-contained)
# uv rebuilds the project wheel only when [tool.uv] cache-keys change (pyproject.toml or src/**/*.py).
RUN --mount=type=cache,target=/root/.cache/uv \
  --mount=type=bind,source=uv.lock,target=uv.lock \
  --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
  --mount=type=bind,source=README.md,target=README.md \
  --mount=type=bind,source=src,target=src \
  uv sync --no-dev --no-editable

# ==========================================
# Final stage: runtime image with venv only (no uv, no sources, no cache)
# ==========================================
FROM base AS final

COPY --from=builder /paimon-venv /paimon-venv

RUN mkdir -p /app/config /app/data && \
  chown nonroot:nonroot /app/data

USER nonroot

VOLUME ["/app/data"]

EXPOSE 8443

ENTRYPOINT ["paimon-bot"]
