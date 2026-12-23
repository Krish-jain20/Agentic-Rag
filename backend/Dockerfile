FROM python:3.12-slim AS base
WORKDIR /srv/backend
RUN pip install --no-cache-dir uv && useradd --create-home --uid 1000 appuser
ENV PATH="/srv/backend/.venv/bin:$PATH"
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev
COPY app ./app

FROM base AS dev
RUN uv sync --frozen
COPY tests ./tests
USER appuser

FROM base AS final
USER appuser
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
