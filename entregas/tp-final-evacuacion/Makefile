PYTHON ?= $(firstword $(wildcard python/.venv/bin/python ../tp3-billar-metegol/python/.venv/bin/python) python3)
export PYTHONPATH := $(CURDIR)/python/src
export MPLBACKEND := Agg

.PHONY: release test sanitize python-env

release:
	$(MAKE) -C cpp release

test: release
	$(MAKE) -C cpp test
	$(PYTHON) -m unittest discover -s python/tests

sanitize:
	$(MAKE) -C cpp sanitize

python-env:
	python3 -m venv python/.venv
	python/.venv/bin/python -m pip install -r python/requirements.txt
