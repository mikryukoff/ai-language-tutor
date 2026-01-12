FROM python:3.13-alpine

WORKDIR /app

RUN adduser -D -u 1000 appuser

RUN apk add --no-cache \
    gcc \
    g++ \
    musl-dev \
    libffi-dev \
    openssl-dev \
    make \
    mariadb-dev \
    netcat-openbsd

RUN pip install --no-cache-dir uv
COPY --chown=appuser:appuser backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev --no-cache

RUN mkdir -p /app/logs && \
    chown -R appuser:appuser /app/logs && \
    chmod 755 /app/logs

COPY --chown=appuser:appuser backend/alembic.ini ./
COPY --chown=appuser:appuser backend/alembic/ ./alembic/

COPY --chown=appuser:appuser backend/entrypoint.sh ./
RUN chmod +x /app/entrypoint.sh

COPY --chown=appuser:appuser backend/app/ ./app/
COPY --chown=appuser:appuser backend/tests/ ./tests/

ENV PYTHONPATH=/app

USER appuser

CMD ["/app/entrypoint.sh"]
