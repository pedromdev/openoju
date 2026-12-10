SHELL := /bin/bash
PY := .venv/bin/python
PIP := .venv/bin/pip
ENV ?= dev
HELM ?= helm

.PHONY: install api worker ui test e2e sample build-ui docker-build docker-up docker-down docker-logs migrate revision \
	local-env local-up local-down local-reset local-logs \
	cloud-setup cloud-check cloud-env cloud-e2e \
	provision-init provision-doctor provision-plan provision-apply helm-lint helm-template test-provision \
	docs-install docs-dev docs-build docs-check \
	screens-up screens-down screens-seed screens-capture

install:
	python3 -m venv .venv
	$(PIP) install --upgrade pip
	$(PIP) install -r backend/requirements-dev.txt
	cd frontend && npm ci

migrate:
	.venv/bin/alembic upgrade head

revision:
	.venv/bin/alembic revision --autogenerate -m "$(m)"

api:
	PYTHONPATH=backend $(PY) -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

worker:
	PYTHONPATH=backend $(PY) -m app.worker

ui:
	cd frontend && npm start

test:
	PYTHONPATH=backend $(PY) -m pytest backend/tests -q

test-provision:
	$(PY) -m pytest scripts/tests -q

sample:
	./scripts/make_sample.sh

build-ui:
	cd frontend && npm run build

docker-build:
	docker compose build

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f --tail=100

# Ambiente local autocontido (volumes nomeados, sem bind mounts do host)
local-env:
	./scripts/local-env.sh

local-up: local-env
	docker compose --env-file .env.local -f compose.local.yml up -d --build

local-down:
	docker compose --env-file .env.local -f compose.local.yml down

local-reset: local-env
	docker compose --env-file .env.local -f compose.local.yml down -v

local-logs:
	docker compose --env-file .env.local -f compose.local.yml logs -f --tail=100

# Provisionamento em Kubernetes (local, on-prem ou nuvem)
e2e:
	$(PY) scripts/e2e.py --token "$(TOKEN)" --video $(VIDEO)

provision-init:
	$(PY) scripts/provision.py init --env $(ENV)

provision-doctor:
	$(PY) scripts/provision.py doctor --env $(ENV)

provision-plan:
	$(PY) scripts/provision.py plan --env $(ENV)

provision-apply:
	$(PY) scripts/provision.py apply --env $(ENV)

helm-lint:
	$(HELM) lint deploy/helm/openoju

helm-template:
	$(HELM) template openoju deploy/helm/openoju -f deploy/helm/openoju/values-minimal.yaml

# Credenciais locais (ficam em .secrets/, nunca versionadas)
cloud-setup:
	./scripts/cloud-setup.sh

cloud-check:
	./scripts/cloud-setup.sh --check

cloud-env:
	./scripts/cloud-env.sh $(CLOUD)

cloud-e2e:
	./scripts/cloud-e2e.sh $(CLOUD) $(ENV)

# Documentação (GitHub Pages)
docs-install:
	cd website && npm ci

docs-dev:
	cd website && npm run dev

docs-check:
	cd website && npm run check

docs-build:
	cd website && npm run build

# Demo isolada para screenshots da documentação (mídia sintética)
screens-up:
	./scripts/screenshots/demo_up.sh

screens-down:
	./scripts/screenshots/demo_down.sh

screens-seed:
	python3 scripts/screenshots/seed.py

screens-capture:
	cd scripts/screenshots && node capture.mjs
