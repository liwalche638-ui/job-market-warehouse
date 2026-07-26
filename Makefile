.PHONY: help build up down logs init-db load load-file psql test test-local clean

# ── Docker ─────────────────────────────────────────────────────
build:        ## Build the Docker image
	docker compose build

up:           ## Start PostgreSQL
	docker compose up -d postgres

down:         ## Stop all services
	docker compose down

logs:         ## Follow loader logs
	docker compose logs -f loader

# ── Database ───────────────────────────────────────────────────
init-db:      ## Initialize schema (create tables)
	docker compose run --rm loader python -m app.main --init-db

psql:         ## Open a psql session
	docker exec -it jma_postgres psql -U jma_user -d job_market

# ── Loading ────────────────────────────────────────────────────
load:         ## Load all JSON files from data/raw/
	docker compose run --rm loader python -m app.main

load-file:    ## Load a specific file — make load-file FILE=data/raw/jobs.json
	docker compose run --rm loader python -m app.main --file $(FILE)

# ── Tests ──────────────────────────────────────────────────────
test:         ## Run tests in Docker
	docker compose --profile test up tests

test-local:   ## Run tests locally
	pytest tests/ -v

# ── Utils ──────────────────────────────────────────────────────
clean:        ## Stop containers and remove volumes
	docker compose down -v

help:         ## Show available commands
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'