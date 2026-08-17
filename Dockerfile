FROM python:3.12-slim AS builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /build
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-editable

COPY . /build
RUN DJANGO_SECRET_KEY=build-placeholder STATICFILES_STORAGE=django.contrib.staticfiles.storage.StaticFilesStorage \
    uv run python manage.py collectstatic --noinput


FROM python:3.12-slim AS runtime

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 curl \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd -g 10001 appuser && useradd -u 10001 -g appuser -s /usr/sbin/nologin -M appuser

COPY --from=builder /build/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH"

WORKDIR /app
COPY . /app
COPY --from=builder /build/staticfiles /app/staticfiles

RUN chown -R appuser:appuser /app

EXPOSE 8000

USER appuser

ENTRYPOINT ["/app/docker-entrypoint.sh"]
