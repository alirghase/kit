.PHONY: check watch

check:
	uv run ruff check .
	uv run pytest -q

watch:
	uv run watchfiles --filter python "make check" .
