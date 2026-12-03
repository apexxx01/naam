PYTHON ?= python3
export PYTHONPATH := src

.PHONY: test eval lint clean data-wikidata data-audit

test:
	$(PYTHON) -m unittest discover -s tests -v

eval:
	$(PYTHON) -m naam.evaluate --entities data/fixtures/entities.jsonl --queries data/fixtures/queries.jsonl --threshold 0.60

data-wikidata:
	$(PYTHON) -m naam.fetch_wikidata --list-blocks
	$(PYTHON) -m naam.fetch_wikidata --block cities --block companies --max-pages 2

data-audit:
	$(PYTHON) -m naam.fetch_aksharantar --lang hin --audit-only

data-langs:
	$(PYTHON) -m naam.fetch_aksharantar --lang hin --lang ben --lang tam --lang mar

pairs-all:
	cat data/processed/aksharantar_hin.jsonl data/processed/aksharantar_ben.jsonl \
	    data/processed/aksharantar_tam.jsonl data/processed/aksharantar_mar.jsonl \
	    > data/processed/pairs_all.jsonl

join: pairs-all
	$(PYTHON) -m naam.join --entities data/raw/wikidata \
	    --pairs data/processed/pairs_all.jsonl --out data/processed/queries.jsonl

train-export:
	$(PYTHON) -m naam.train_export

adaption-plan:
	$(PYTHON) -m naam.adaption_run plan

lint:
	$(PYTHON) -m compileall -q src tests

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
