PYTHON ?= $(or $(wildcard .venv/bin/python),python3)
INPUT ?= examples/web_server.cfg
export PYTHONPATH := src

.PHONY: setup run test

setup:
	python3 -m venv .venv
	.venv/bin/python -m pip install -r requirements.txt

run:
	$(PYTHON) -m configxml --input "$(INPUT)"

test:
	$(PYTHON) -m unittest discover -s tests -v
