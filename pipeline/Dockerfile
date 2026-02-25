FROM python:3.12.1-slim

# Copy uv binary from a pinned image digest for reproducible builds
COPY --from=ghcr.io/astral-sh/uv@sha256:476133fa2aaddb4cbee003e3dc79a88d327a5dc7cb3179b7f02cabd8fdfbcc6e /uv /bin/

# Set working directory
WORKDIR /app

# Add virtual environment to PATH so we can use installed packages
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HOME=/home/app
ENV UV_CACHE_DIR=/home/app/.cache/uv

# Copy dependency files first (better layer caching)
COPY "pyproject.toml" "uv.lock" ".python-version" ./
# Install dependencies exactly as pinned in uv.lock
RUN uv sync --frozen
ENV OUTPUT_DIR=/output
RUN mkdir -p /output \
    && addgroup --system app \
    && adduser --system --ingroup app --home /home/app app \
    && mkdir -p /home/app/.cache/uv \
    && chown -R app:app /app /output /home/app
VOLUME ["/output"]
# Copy application code
COPY --chown=app:app pipeline.py main.py ingest_stars.py ./

USER app

# Set entry point
ENTRYPOINT ["uv", "run", "python"]
CMD ["ingest_stars.py"]
