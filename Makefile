PYTHON ?= python

.PHONY: all run test clean

all: run test

run:
	$(PYTHON) -m src.run_all

test:
	$(PYTHON) -m pytest -v

clean:
	rm -rf results/* .pytest_cache __pycache__ src/__pycache__ tests/__pycache__

