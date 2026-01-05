.PHONY: help install setup db-up db-down db-reset run worker scheduler test clean

help:
	@echo "Comandos disponíveis:"
	@echo "  make install       - Instala dependências"
	@echo "  make setup         - Setup inicial (cria .env e sobe containers)"
	@echo "  make db-up         - Sobe Postgres e Redis"
	@echo "  make db-down       - Para Postgres e Redis"
	@echo "  make db-reset      - Reseta banco de dados"
	@echo "  make run           - Roda API FastAPI"
	@echo "  make worker        - Roda worker RQ"
	@echo "  make scheduler     - Roda scheduler"
	@echo "  make test          - Roda testes"
	@echo "  make clean         - Limpa arquivos temporários"

install:
	pip3 install -r requirements.txt

setup:
	@if [ ! -f .env ]; then cp .env.example .env; echo "Arquivo .env criado. Configure o META_ACCESS_TOKEN!"; fi
	docker-compose up -d
	@echo "Aguardando containers..."
	sleep 5
	@echo "Setup completo!"

db-up:
	docker-compose up -d

db-down:
	docker-compose down

db-reset:
	docker-compose down -v
	docker-compose up -d
	@echo "Aguardando Postgres..."
	sleep 5

run:
	PYTHONPATH=. python3 app/main.py

worker:
	PYTHONPATH=. rq worker collect analyze default --url redis://localhost:6379/0

scheduler:
	PYTHONPATH=. python3 worker/scheduler.py

test:
	PYTHONPATH=. pytest tests/ -v

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.log" -delete