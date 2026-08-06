PYTHON      := python3
PIP         := $(PYTHON) -m pip
MAIN        := a_maze_ing.py
CONFIG      := config.txt

.PHONY: install run debug clean lint lint-strict fclean re

install:
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

run:
	$(PYTHON) $(MAIN) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports \
	       --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict

clean:
	@rm -rf __pycache__ .mypy_cache .pytest_cache
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type f -name "*.pyc" -delete

fclean: clean
	@rm -rf build dist *.egg-info

re: fclean install