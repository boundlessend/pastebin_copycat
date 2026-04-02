PYTHON ?= python3
PIP ?= $(PYTHON) -m pip
UVICORN ?= $(PYTHON) -m uvicorn
ALEMBIC ?= $(PYTHON) -m alembic
PYTEST ?= $(PYTHON) -m pytest

.PHONY: install up-db down-db migrate run test check

install:
	$(PIP) install -r requirements.txt

up-db:
	docker compose up -d postgres

down-db:
	docker compose down

migrate:
	$(ALEMBIC) upgrade head

run:
	$(UVICORN) app.main:app --reload

test:
	$(PYTEST) -q

check:
	$(PYTHON) -m compileall app tests
	$(PYTEST) -q
