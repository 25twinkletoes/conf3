.PHONY: install test run clean

install:
	python -m pip install -r requirements.txt

test:
	PYTHONPATH=src pytest -v

run:
	PYTHONPATH=src python -m config_parser.cli

clean:
	rm -rf __pycache__ .pytest_cache src/config_parser/__pycache__ tests/__pycache__
