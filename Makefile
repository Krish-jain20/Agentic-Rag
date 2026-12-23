.PHONY: up down test lint documents ingest eval-smoke eval

up:            ## Start Qdrant and the API, wait until both are healthy
	docker compose up --build --detach --wait

down:
	docker compose down

test:          ## All unit tests. No key and no Docker needed
	cd backend && uv run pytest -q

lint:
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy

documents:     ## Rebuild the synthetic PDFs and facts.yaml from the fixed seed
	cd backend && uv run python ../data/generator/generate.py

ingest:        ## Fill Qdrant from data/documents. Needs `make up`
	cd backend && uv run python -m app.ingestion.run

eval-smoke:
	@echo "Not built yet: arrives in B2" && exit 1

eval:
	@echo "Not built yet: arrives in B2" && exit 1
