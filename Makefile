run:
	uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

dev:
	python dev_server.py

dev-docker:
	docker-compose -f docker-compose.dev.yml up --build

ingest:
	python ingestion/ingest_cases.py

test:
	pytest -q

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install pytest
