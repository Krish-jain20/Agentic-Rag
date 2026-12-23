.PHONY: up down test lint ingest eval-smoke eval

up:            ## Start Qdrant and the API, wait until both are healthy
	docker compose up --build --detach --wait

down:
	docker compose down

test:          ## All unit tests. No key and no Docker needed
	cd backend && uv run pytest -q

lint:
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy

ingest:
	@echo "Not built yet: arrives in B1" && exit 1

eval-smoke:
	@echo "Not built yet: arrives in B2" && exit 1

eval:
	@echo "Not built yet: arrives in B2" && exit 1
