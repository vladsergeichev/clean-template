.PHONY: migrate
migrate:
	poetry run alembic -c src/migrations/alembic.ini upgrade head

.PHONY: downgrade
downgrade:
	poetry run alembic -c src/migrations/alembic.ini downgrade -1

.PHONY: migrations
migrations:
	poetry run alembic -c src/migrations/alembic.ini revision --autogenerate

.PHONY: lint
lint:
	poetry run ruff format . && poetry run ruff check --fix --unsafe-fixes --select I && poetry run ruff check --fix

.PHONY: run
run:
	poetry run python -m src.main



