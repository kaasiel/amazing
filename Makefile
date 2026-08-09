VENV        := venv
PYTHON      := $(VENV)/bin/python3
PIP         := $(VENV)/bin/python3 -m pip
FLAKE8      := $(VENV)/bin/flake8
MYPY        := $(VENV)/bin/mypy
MAIN        := a_maze_ing.py
CONFIG      := config.txt

install:
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip --quiet
	$(PIP) install -r requirements.txt --quiet

run:
	$(PYTHON) $(MAIN) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

lint:
	$(FLAKE8) . --exclude=$(VENV)
	$(MYPY) . --warn-return-any --warn-unused-ignores --ignore-missing-imports \
	       --disallow-untyped-defs --check-untyped-defs --exclude $(VENV)

lint-strict:
	$(FLAKE8) . --exclude=$(VENV)
	$(MYPY) . --strict --exclude $(VENV)

build:
	$(PIP) install mazegen-1.0.0-py3-none-any.whl

clean:
	@rm -rf __pycache__ .mypy_cache .pytest_cache
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type f -name "*.pyc" -delete

fclean: clean
	@rm -rf build dist *.egg-info

re: fclean install

.PHONY: install run debug clean lint lint-strict fclean re
