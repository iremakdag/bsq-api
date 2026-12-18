# Shortcuts used by developers and by the CI pipeline
.PHONY: build lint test run clean

build:
	$(MAKE) -C bsq

lint:
	ruff check app tests
	ruff format --check app tests

test: build
	pytest -v

run: build
	uvicorn app.main:app --host 0.0.0.0 --port 8000

clean:
	$(MAKE) -C bsq fclean
