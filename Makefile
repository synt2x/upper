PYTHON ?= python3
PYTEST = $(PYTHON) -m pytest

.PHONY: help test run check install

help:
	@echo "Available targets:"
	@echo "  make test     Run the test suite"
	@echo "  make run      Show a snake_case conversion example"
	@echo "  make check    Byte-compile upper.py"
	@echo "  make install  Install the script to ~/.local/bin"

test:
	$(PYTEST) -q

run:
	$(PYTHON) upper.py --mode snake "Привет, мир!"

check:
	$(PYTHON) -m py_compile upper.py

install:
	mkdir -p $(HOME)/.local/bin
	cp upper.py $(HOME)/.local/bin/upper
	chmod +x $(HOME)/.local/bin/upper
	@echo "Installed to $(HOME)/.local/bin/upper"
