FROM python:3.12-slim AS base
WORKDIR /srv/backend
RUN pip install --no-cache-dir uv && useradd --create-home --uid 1000 appuser
ENV PATH="/srv/backend/.venv/bin:$PATH"
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev
# The local models are part of the image, so a start needs no download
ENV HF_HOME=/srv/models HF_HUB_DISABLE_XET=1 HF_HUB_DOWNLOAD_TIMEOUT=60
COPY app/__init__.py app/config.py ./app/
COPY app/retrieval/download.py ./app/retrieval/
RUN python -m app.retrieval.download && chmod -R a+rX /srv/models
ENV HF_HUB_OFFLINE=1
# Call counter and answer cache. Open to every user, because `make` runs the containers as the host user
RUN install -d -m 0777 /srv/.cache
# New files stay writable for the next user too: `make up` and `docker compose up` may run as different users
ENTRYPOINT ["sh", "-c", "umask 0 && exec \"$@\"", "--"]
COPY app ./app

FROM base AS dev
RUN uv sync --frozen
COPY tests ./tests
ENV HOME=/tmp
USER appuser

FROM base AS final
USER appuser
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
