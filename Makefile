# Tbilisi apartment estimator: common commands. `make` lists them.
.DEFAULT_GOAL := help
PORT ?= 8000
GCLOUD_CONFIG ?= $(HOME)/.config/gcloud-sasha
SERVICE_ACCOUNT ?= apt-estimator-api@sasha-ops.iam.gserviceaccount.com
export GCLOUD_ADC ?= $(GCLOUD_CONFIG)/application_default_credentials.json

.PHONY: help install test test-engine test-backend lint run login crawl build up down logs restart shell db psql server-up

help:  ## List the commands
	@grep -hE '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-14s %s\n", $$1, $$2}'

install:  ## Install the engine's and the backend's libraries
	cd engine && uv sync
	cd backend && uv sync

test: test-engine test-backend  ## Run all tests (no network, no model calls)

test-engine:  ## Engine tests
	cd engine && uv run pytest -q

test-backend: db  ## Backend tests (on a throwaway PostgreSQL database, dropped afterwards)
	cd backend && uv run pytest -q

lint:  ## Check the code for undefined names and unused imports
	uvx ruff check --select F821,F811,F401 engine/src backend/app

db:  ## Start PostgreSQL in Docker (this Mac's port 5434; data kept in the pgdata volume)
	docker compose up -d --wait db

psql:  ## Open a SQL prompt on the database
	docker compose exec db sh -c 'psql -U "$$POSTGRES_USER" "$$POSTGRES_DB"'

run: db  ## Start the API here, without Docker (http://localhost:8000/docs)
	cd backend && uv run uvicorn app.main:app --reload --port $(PORT)

login:  ## Google login for Gemini as the service account (opens the browser; the VM needs none)
	CLOUDSDK_CONFIG=$(GCLOUD_CONFIG) gcloud auth application-default login --impersonate-service-account $(SERVICE_ACCOUNT)

crawl:  ## Fresh local copy of myhome.ge (about an hour; needed every 3 days)
	cd engine && uv run python scripts/crawl_market.py --fresh

build:  ## Build the Docker image
	docker compose build

up:  ## Start the API in Docker (http://localhost:8000/docs)
	@test -f $(GCLOUD_ADC) || { echo "No Google login at $(GCLOUD_ADC): run make login"; exit 1; }
	@mkdir -p backend/data
	docker compose up -d --build
	@echo "API: http://localhost:$(PORT)/docs"

down:  ## Stop the Docker API
	docker compose down

server-up:  ## On the server: build and start without the Mac's sign-in file (the VM signs in by itself)
	docker compose -f docker-compose.yml up -d --build --wait

logs:  ## Follow the Docker API's log
	docker compose logs -f api

restart:  ## Restart the Docker API
	docker compose restart api

shell:  ## A shell inside the running container
	docker compose exec api bash
