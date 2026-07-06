.PHONY: install ingest serve digest schedule test

install:
	pip install -r requirements.txt

ingest:
	python -m specsage.cli ingest

serve:
	python -m specsage.cli serve

digest:
	python -m specsage.cli digest

schedule:
	python -m specsage.cli schedule

test:
	pytest -v
