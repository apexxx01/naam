PYTHON ?= python3
export PYTHONPATH := src

# Scoring runs the checkpoint locally: MLX needs its own interpreter, and the
# base model is the same weights the adapter was trained on.
MLX_PYTHON ?= /Library/Frameworks/Python.framework/Versions/3.14/bin/python3
MODEL ?= mlx-community/Qwen3.5-2B-4bit

.PHONY: test eval lint clean data-wikidata data-audit tune score-base score-arm4 verify

test:
	$(PYTHON) -m unittest discover -s tests -v

# One command for a judge: seal intact, result files present, all six links live.
verify:
	$(PYTHON) scripts/verify_release.py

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

adaption-models:
	$(PYTHON) -m naam.adaption_run models

adaption-upload:
	$(PYTHON) -m naam.adaption_run upload

adaption-launch:
	$(PYTHON) -m naam.adaption_run launch --dataset-id $(DATASET_ID) --wait

tune:
	$(PYTHON) -m naam.tune --holdout data/processed/holdout_rerank.jsonl \
	    --seal data/processed/holdout_seal.json --json results/tuning.json

arm3:
	$(PYTHON) -m naam.exact_match --json results/arm3-exact.json

score-base:
	$(PYTHON) -m naam.score_arm --model $(MODEL) --thinking off \
	    --json results/arm1-base.json

# MODEL=<fused dir> once fused. --thinking off matters: the tuned model writes a
# numbered "Thinking Process:" trace, and with a short reply budget the first
# integer in it is always 1, which scores every row as option 1 (0.1935, the
# rate at which option 1 happens to be gold). Scoring must read the answer, not
# the plan, so thinking is disabled exactly as it is for the base arm.
score-arm4:
	$(PYTHON) -m naam.score_arm --model $(MODEL) --thinking off \
	    $(if $(ADAPTER),--adapter $(ADAPTER)) --json results/arm4-score.json

fuse-lora:
	$(MLX_PYTHON) -m naam.fuse_lora --base $(BASE) --adapter $(ADAPTER) --out $(FUSED)

score-fused:
	$(PYTHON) -m naam.score_arm --model artifacts/naam-rerank-fused --thinking off \
	    --json results/arm4-score.json

lint:
	$(PYTHON) -m compileall -q src tests

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
