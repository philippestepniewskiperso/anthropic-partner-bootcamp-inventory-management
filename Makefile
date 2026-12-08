.PHONY: help install dev backend frontend test stop

SHELL := /bin/bash

help: ## Affiche les commandes disponibles
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  make %-10s %s\n", $$1, $$2}'

install: ## Installe les dépendances backend et frontend
	cd server && uv sync
	cd client && npm install

dev: ## Lance backend (8001) et frontend (3000) ensemble, Ctrl-C arrête les deux
	@trap 'kill 0' INT TERM EXIT; \
	(cd server && uv run python main.py) & \
	(cd client && npm run dev) & \
	wait

backend: ## Lance seulement le backend (http://localhost:8001)
	cd server && uv run python main.py

frontend: ## Lance seulement le frontend (http://localhost:3000)
	cd client && npm run dev

test: ## Lance les tests backend
	cd tests && uv run --project ../server pytest

stop: ## Arrête les serveurs qui tournent sur les ports 8001 et 3000
	-@lsof -ti:8001 -ti:3000 | xargs kill 2>/dev/null || true
