# Makefile for ESPN NCAAF MCP Server

.PHONY: help build run stop logs clean test install dev

help:
	@echo "ESPN NCAAF MCP Server - Available commands:"
	@echo "  make build      - Build Docker image"
	@echo "  make run        - Run Docker container"
	@echo "  make stop       - Stop Docker container"
	@echo "  make logs       - View Docker logs"
	@echo "  make clean      - Clean Docker resources"
	@echo "  make install    - Install dependencies locally"
	@echo "  make dev        - Run locally in development mode"
	@echo "  make test       - Run tests (when implemented)"

build:
	docker build -t espn-ncaaf-mcp:latest .

run:
	docker-compose up

run-detached:
	docker-compose up -d

stop:
	docker-compose down

logs:
	docker-compose logs -f

clean:
	docker-compose down -v
	docker rmi espn-ncaaf-mcp:latest || true

install:
	pip install -r requirements.txt
	pip install -e .

dev:
	python -m espn_ncaaf_mcp.server

test:
	pytest tests/

rebuild:
	docker-compose build --no-cache

shell:
	docker-compose exec espn-ncaaf-mcp /bin/bash

