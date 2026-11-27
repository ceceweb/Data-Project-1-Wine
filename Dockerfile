FROM python:3.13-slim
LABEL org.opencontainers.image.title="wine-etl" \
    org.opencontainers.image.description="ETL pipeline: average alcohol by wine type and quality (UCI Wine Quality)" \
    org.opencontainers.image.source="https://github.com/ceceweb/Data-Project-1-Wine"
COPY --from=ghcr.io/astral-sh/uv:0.12.18 /uv /bin/uv
RUN useradd --create-home app
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-cache
COPY src/ ./src/
COPY tests/ ./tests/
COPY data/sample/ ./data/sample/
RUN mkdir -p output && chown -R app:app /app
ENV PATH=/app/.venv/bin:${PATH} PYTHONPATH=/app/src
USER app
CMD ["python", "-m", "wine_etl.pipeline"]