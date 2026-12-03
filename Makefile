PYTHON ?= python3
export PYTHONPATH := src

.PHONY: test eval lint clean data-wikidata data-audit

test:
	$(PYTHON) -m unittest discover -s tests -t . -v

eval:
	$(PYTHON) -m naam.evaluate --entities data/fixtures/entities.jsonl --queries data/fixtures/queries.jsonl --threshold 0.60

data-wikidata:
	$(PYTHON) -m naam.fetch_wikidata --list-blocks
	$(PYTHON) -m naam.fetch_wikidata --block cities --block companies --max-pages 2

data-audit:
	$(PYTHON) -m naam.fetch_aksharantar --lang hin --audit-only

lint:
	$(PYTHON) -m compileall -q src tests

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
