.PHONY: test-setup test
PYTHON = .venv/bin/python

test-setup:
	uv venv --allow-existing --python 3.12 .venv
	uv pip sync --python $(PYTHON) requirements-test.txt

test:
	$(PYTHON) -m unittest discover -s model-fit/tests -v
	$(PYTHON) scripts/test-install-plugins.py
