.PHONY: api web check

api:
	cd api && python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

web:
	cd web && npm run dev

check:
	cd api && ruff check . && pytest
	cd web && npm run lint && npm run typecheck
