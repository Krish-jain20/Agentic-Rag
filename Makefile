.PHONY: up down test test-attacks lint documents ingest orders eval-retrieval eval-claims eval-trace eval-fallback eval-speed eval-ranks eval-attacks eval-guard attack-documents attack-pages grading-sheet gate eval-smoke eval site-pages

# A results file is named after the commit. "-dirty" says that the code was changed since
SHA = $(shell git rev-parse --short HEAD)$(shell test -z "$$(git status --porcelain --untracked-files=no)" || echo -dirty)
# The containers run as you, so new files in data/ and evals/ belong to you
export HOST_USER = $(shell id -u):$(shell id -g)
TOOLS = GIT_SHA=$(SHA) docker compose --profile tools run --build --rm tools

up:            ## Start everything and wait until it is healthy. Website: http://localhost:3000
	docker compose up --build --detach --wait

down:
	docker compose down

test:          ## All unit tests. No key and no Docker needed. First: npm ci --prefix frontend
	cd backend && uv run pytest -q
	cd frontend && npm test

test-attacks:  ## Attack the real sandbox and the real order database. Needs `make up`
	docker compose --profile test run --build --rm tests

lint:
	cd backend && uv run ruff check . ../evals ../frontend/scripts && uv run ruff format --check . ../evals ../frontend/scripts && uv run mypy
	cd frontend && npm run typecheck

documents:     ## Rebuild the synthetic PDFs and facts.yaml from the fixed seed
	cd backend && uv run python ../data/generator/generate.py

site-pages:    ## Pictures, line positions and the map of the pages for the website. Needs poppler
	cd backend && PYTHONPATH=.:.. uv run python ../frontend/scripts/pages.py

ingest:        ## Fill Qdrant from data/documents. Needs `make up`
	$(TOOLS) python -m app.ingestion.run

orders:        ## Fill PostgreSQL from the Olist CSV files in data/raw. Needs `make up`
	$(TOOLS) python -m app.orders.load

# Search only: free, no key
eval-retrieval: ## Example: make eval-retrieval VERSION=base SEARCH=dense RERANK=false
	$(TOOLS) env SEARCH=$(or $(SEARCH),hybrid) RERANK=$(or $(RERANK),true) python -m evals.runners.retrieval --version $(VERSION)

eval-claims:   ## Test the claim check on saved answers. Example: make eval-claims FILE=... VERSION=u4
	$(TOOLS) python -m evals.runners.claims --file $(FILE) --version $(VERSION)

eval-trace:    ## Time, calls and tokens for each step of saved answers. Example: make eval-trace FILE=... VERSION=base-v1
	$(TOOLS) python -m evals.runners.trace --file $(FILE) --version $(VERSION)

eval-fallback: ## One question while the main model never answers. Needs 2 model calls
	$(TOOLS) python -m evals.runners.fallback --version $(VERSION)

attack-documents: ## Copies of 6 PDFs with planted instructions, only for eval-attacks
	cd backend && uv run python ../data/generator/attacks.py

attack-pages:  ## Pictures of the attacked pages for the website. Needs poppler
	cd backend && uv run python ../frontend/scripts/attacks.py

eval-attacks:  ## 8 attacks with planted instructions. About 25 model calls. Example: make eval-attacks VERSION=u8-before
	$(TOOLS) python -m evals.runners.attacks --version $(VERSION)

eval-guard:    ## What our code does with the 8 attacks. No model calls
	$(TOOLS) python -m evals.runners.guard --version $(VERSION)

eval-ranks:    ## The ranks of every list for some saved runs. No model calls
	$(TOOLS) python -m evals.runners.ranks --version $(VERSION)

eval-speed:    ## New question and repeated question, asked over HTTP. About 11 model calls
	$(TOOLS) python -m evals.runners.speed --version $(VERSION)

grading-sheet: ## A CSV to grade saved answers by hand. Example: make grading-sheet FILE=2026-12-23-d11753f-base-v1.json
	cd backend && PYTHONPATH=..:. uv run python -m evals.runners.sheet --file $(FILE)

gate:          ## Stops when the search is worse than the saved scores. No key needed. Runs in CI
	$(TOOLS) python -m evals.runners.gate

eval-smoke:    ## 10 fixed questions with cached answers
	$(TOOLS) python -m evals.runners.answers --smoke

eval:          ## All questions, cache off. Example: make eval VERSION=base-v1
	$(TOOLS) python -m evals.runners.answers --version $(VERSION)
