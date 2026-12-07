.PHONY: install dev test build

install:
	cd backend && python -m venv .venv && .venv/bin/pip install -r requirements.txt
	npm --prefix frontend install

dev:
	node scripts/dev.mjs

test:
	cd backend && .venv/bin/pytest

build:
	npm --prefix frontend run build
