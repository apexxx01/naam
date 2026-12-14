"""One command a judge can run: are the releases live, and is the seal intact?

Checks, in this order:

1. The holdout seal matches the sealed file (local, offline).
2. Every public link answers 200.
3. The result files the docs quote are present.

Exit code 0 only if all three pass. Needs the network for step 2; steps 1 and 3
run offline.

    python3 scripts/verify_release.py
    make verify
"""

from __future__ import annotations

import hashlib
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

LINKS = {
    "repository": "https://github.com/apexxx01/naam",
    "model (HF)": "https://huggingface.co/theundisputedgoat/naam-rerank",
    "dataset (HF)": "https://huggingface.co/datasets/theundisputedgoat/naam-indic-entity-resolution",
    "dataset (Kaggle)": "https://www.kaggle.com/datasets/apex001/naam-indic-entity-resolution",
    "model (Kaggle)": "https://www.kaggle.com/models/apex001/naam-rerank",
    "demo (Kaggle)": "https://www.kaggle.com/code/apex001/naam-rerank-demo",
}

RESULT_FILES = [
    "results/arm1-base.json",
    "results/arm3-exact.json",
    "results/arm4-score.json",
    "results/arm5-fusion.json",
    "results/tuning.json",
    "results/per-language.json",
    "results/error-analysis.json",
    "results/fusion-lambda.json",
    "results/adaption-platform.json",
    "results/visualize-crosscheck.json",
    "VISUALIZE_FINDINGS.md",
    "FORM_FILL.md",
]

SCREENSHOTS = [
    "docs/visualize/00-session-start.webp",
    "docs/visualize/01-language-split.webp",
    "docs/visualize/02-one-template.webp",
    "docs/visualize/03-six-options.webp",
    "docs/visualize/04-entity-types.webp",
    "docs/visualize/05-single-digit.webp",
]


def check_seal() -> tuple[bool, str]:
    holdout = ROOT / "data/processed/holdout_rerank.jsonl"
    seal = ROOT / "data/processed/holdout_seal.json"
    if not (holdout.exists() and seal.exists()):
        return False, "holdout or seal file missing"
    expected = json.loads(seal.read_text(encoding="utf-8"))
    expected = expected.get("sha256") or expected.get("holdout_seal")
    actual = hashlib.sha256(holdout.read_bytes()).hexdigest()
    return (expected == actual), f"seal {str(expected)[:12]}… {'matches' if expected == actual else 'DIFFERS'}"


def check_links(timeout: int = 20) -> tuple[bool, list[str]]:
    lines, ok = [], True
    for name, url in LINKS.items():
        request = urllib.request.Request(url, method="GET", headers={"User-Agent": "naam-verify"})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                code = response.status
        except urllib.error.HTTPError as exc:
            code = exc.code
        except Exception as exc:  # noqa: BLE001 - network failures are a FAIL, not a crash
            code = f"error: {type(exc).__name__}"
        ok = ok and code == 200
        lines.append(f"{name:18} {code} {url}")
    return ok, lines


def check_results() -> tuple[bool, list[str]]:
    wanted = RESULT_FILES + SCREENSHOTS
    missing = [name for name in wanted if not (ROOT / name).exists()]
    return (not missing), [f"missing: {name}" for name in missing] or [f"{len(wanted)} result files and screenshots present"]


def main() -> int:
    seal_ok, seal_line = check_seal()
    files_ok, file_lines = check_results()
    links_ok, link_lines = check_links()
    print("seal:", "PASS" if seal_ok else "FAIL", "-", seal_line)
    print("results:", "PASS" if files_ok else "FAIL")
    for line in file_lines:
        print("  ", line)
    print("links:", "PASS" if links_ok else "FAIL")
    for line in link_lines:
        print("  ", line)
    ok = seal_ok and files_ok and links_ok
    print()
    print("RELEASE", "OK" if ok else "NOT OK")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
