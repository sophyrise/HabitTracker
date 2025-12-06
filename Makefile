help:
	echo "WIP"

install:
	python -m pip install --upgrade pip
	python -m pip install --upgrade poetry
	poetry install --no-root

lock:
	poetry lock

update:
	poetry update

format:
	poetry run ruff format habits tests
	poetry run ruff check  habits tests --fix

format-unsafe:
	poetry run ruff check habits tests --fix --unsafe-fixes

lint:
	poetry check --strict
	poetry run ruff format habits tests --check
	poetry run ruff check  habits tests
	poetry run mypy --explicit-package-bases habits tests

test:
	poetry run pytest \
		--last-failed \
		--cov

