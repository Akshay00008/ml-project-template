# Short commands. On Windows without `make`, run the command on the indented line yourself.
.PHONY: setup test lint format eval serve

setup:   ## install everything
	pip install -e ".[dev,domain]"
test:    ## run tests with coverage
	pytest --cov=src
lint:    ## style and type checks
	ruff check src tests
	mypy src
format:  ## auto-format
	ruff format src tests
eval:    ## evaluation harness (Phase 03 onwards)
	python -m src.evals.eval
serve:   ## run the API (Phase 07, once src/api/main.py defines `app`)
	uvicorn src.api.main:app --reload
