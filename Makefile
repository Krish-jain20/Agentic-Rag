.PHONY: up down test lint documents ingest eval-retrieval eval-smoke eval

up:            ## Start Qdrant and the API, wait until both are healthy
	docker compose up --build --detach --wait

down:
	docker compose down

test:          ## All unit tests. No key and no Docker needed
	cd backend && uv run pytest -q

lint:
	cd backend && uv run ruff check . ../evals && uv run ruff format --check . ../evals && uv run mypy

documents:     ## Rebuild the synthetic PDFs and facts.yaml from the fixed seed
	cd backend && uv run python ../data/generator/generate.py

ingest:        ## Fill Qdrant from data/documents. Needs `make up`
	cd backend && uv run python -m app.ingestion.run

# Search only: free, no key
eval-retrieval: ## Example: make eval-retrieval VERSION=base
	cd backend && PYTHONPATH=.:.. uv run python -m evals.runners.retrieval --version $(VERSION)

eval-smoke:    ## 10 fixed questions. Answers are added in B3
	cd backend && PYTHONPATH=.:.. uv run python -m evals.runners.retrieval --version smoke --smoke

eval:
	@echo "Not built yet: end-to-end scoring arrives in B3" && exit 1
