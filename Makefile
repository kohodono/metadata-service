# aso-service — common tasks
#
# Override vars on the command line, e.g.:
#   make run APP=waverate MODEL=opus CONC=4
#   make run-one LOCALE=en-US
#   make web PORT=8765

APP    ?= waverate
PORT   ?= 8765
HOST   ?= 127.0.0.1
MODEL  ?= sonnet
CONC   ?= 4
LOCALE ?=

.DEFAULT_GOAL := help

.PHONY: help install web run run-one test apps versions clean

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

install: ## Create venv and install (dev + web + agent extras)
	uv venv
	uv pip install -e ".[dev,web,agent]"

web: ## Run the local web UI + API (http://HOST:PORT)
	uv run aso web --host $(HOST) --port $(PORT)

run: ## Propose all locales (vars: APP, MODEL, CONC)
	uv run aso run --app $(APP) --stage propose --model $(MODEL) --concurrency $(CONC) $(if $(LOCALE),--locale $(LOCALE),)

run-one: ## Propose a single locale (LOCALE=en-US)
	@test -n "$(LOCALE)" || (echo "set LOCALE, e.g. make run-one LOCALE=en-US" && exit 1)
	uv run aso run --app $(APP) --stage propose --model $(MODEL) --concurrency 1 --locale $(LOCALE)

test: ## Run the unit tests
	uv run pytest -q

apps: ## List configured apps
	uv run aso apps

versions: ## List App Store versions for APP (via the API helper)
	uv run python -c "from aso.config import load_app; from aso.clients.asc_read import ASCReadClient as C; import json; print(json.dumps(C.for_app(load_app('$(APP)')).list_versions(load_app('$(APP)').asc_app_id), indent=2))"

clean: ## Remove venv and caches
	rm -rf .venv .pytest_cache
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
