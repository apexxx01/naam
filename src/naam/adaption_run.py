"""Drive the AutoScientist arm through Adaption's REST API, stdlib only.

Why REST instead of the `adaption` SDK: this repo has no dependencies by
policy, so the training arm must be launchable on a clean machine with nothing
but Python 3.9. These are the same endpoints the SDK calls.

Credit discipline is in the command design:

* ``plan`` is the default and makes **no network writes at all**. It counts the
  rows and prints exactly what would be uploaded and trained.
* ``upload`` uploads the dataset and stops before any training run.
* ``launch`` is the only command that can spend credits, and it says so.

The one preflight that is read-only is ``models``, which needs a key because
the endpoint is authenticated.

Status: the request/response shapes below follow the published API reference,
but this script has **not been exercised against the live API** — there is no
key on this machine yet. First real run should be ``plan``, then ``models``,
then ``upload``, then ``launch``. Anything the server rejects prints its body
verbatim instead of being swallowed.

Key handling: ``ADAPTION_API_KEY`` wins; otherwise the key is read from
``.env.adaption`` (gitignored), so it never has to be exported, pasted, or
committed. ``ADAPTION_KEY_FILE`` points the fallback somewhere else.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://api.prod.adaptionlabs.ai/api/v1"
KEY_ENV = "ADAPTION_API_KEY"
# Fallback so the key never enters shell history, a paste, or a commit.
KEY_FILE_ENV = "ADAPTION_KEY_FILE"
KEY_FILE = ".env.adaption"
# Smallest instruct model in GET /autoscientist/models that is under 10B and
# covers Indic scripts well. 0.8B is not in the catalog; list it with `models`.
DEFAULT_MODEL = "Qwen/Qwen3.5-2B"


class ApiError(RuntimeError):
    pass


def _token() -> str:
    key = os.environ.get(KEY_ENV, "").strip()
    if key:
        return key
    path = Path(os.environ.get(KEY_FILE_ENV, KEY_FILE))
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith(f"{KEY_ENV}="):
                line = line[len(KEY_ENV) + 1:]
            return line.strip()
    raise SystemExit(
        f"{KEY_ENV} is not set. Create a key in Adaption under "
        f"Settings -> API keys, then either export {KEY_ENV} for this shell "
        f"or write the key (or {KEY_ENV}=<key>) into {KEY_FILE}, which is "
        "gitignored so it never lands in shell history or a commit."
    )


def _call(
    method: str,
    path: str,
    token: str,
    payload: dict | None = None,
    stream: bool = False,
    timeout: int = 300,
):
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        BASE + path,
        data=body,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/octet-stream" if stream else "application/json",
            "Content-Type": "application/json",
        },
    )
    try:
        response = urllib.request.urlopen(request, timeout=timeout)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:2000]
        raise ApiError(f"{method} {path} -> HTTP {exc.code}: {detail}") from exc
    if stream:
        return response
    return json.loads(response.read().decode("utf-8"))


def _put_file(url: str, path: Path, timeout: int = 600) -> None:
    with path.open("rb") as handle:
        request = urllib.request.Request(
            url, data=handle.read(), method="PUT",
            headers={"Content-Type": "application/x-ndjson"},
        )
    try:
        urllib.request.urlopen(request, timeout=timeout).read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:2000]
        raise ApiError(f"upload PUT -> HTTP {exc.code}: {detail}") from exc


def count_rows(path: Path) -> int:
    with path.open(encoding="utf-8") as handle:
        return sum(1 for line in handle if line.strip())


def plan(train_path: Path, model: str, k_preview: int = 2) -> dict:
    rows = count_rows(train_path)
    with train_path.open(encoding="utf-8") as handle:
        preview = [json.loads(line) for line in handle if line.strip()][:k_preview]
    return {
        "train_file": str(train_path),
        "rows": rows,
        "meets_sft_minimum": rows >= 1000,
        "model": model,
        "training_method": "instruction",
        "training_type": "lora",
        "dataset_processing_mode": "raw",
        "column_mapping": {"prompt": "prompt", "completion": "completion"},
        "preview": preview,
        "next": [
            "python3 -m naam.adaption_run models",
            "python3 -m naam.adaption_run upload --train " + str(train_path),
            "python3 -m naam.adaption_run launch --dataset-id <id>",
        ],
    }


def upload_dataset(train_path: Path, token: str, name: str) -> dict:
    # Verified against the live API on 2026-12-04. The shape is exact:
    # ``processing_mode`` and ``column_mapping`` are fields of ``source``.
    # A top-level ``name`` is a 500; a top-level ``processing_mode`` is
    # silently ignored, which leaves the dataset at ``awaiting_input``
    # (awaiting_column_selection) and ``POST /autoscientist`` rejects it with
    # 422 TRAINING_DATASET_NOT_PREPARED. ``raw`` keeps the candidate-list
    # prompts byte-identical; ``adapt`` would rephrase them and destroy the
    # task being trained.
    created = _call(
        "POST", "/datasets", token,
        {
            "source": {
                "type": "file",
                "name": name,
                "file_format": "jsonl",
                "processing_mode": "raw",
                "column_mapping": {"prompt": "prompt", "completion": "completion"},
            },
        },
    )
    dataset_id = created.get("dataset_id")
    instructions = created.get("upload_instructions") or {}
    for field in ("url", "s3_key"):
        if not instructions.get(field):
            raise ApiError(f"create dataset returned no upload_instructions.{field}")
    data = train_path.read_bytes()
    _put_file(instructions["url"], train_path)
    # The per-dataset completion endpoint takes the sha256 of the bytes PUT.
    complete = _call(
        "POST", f"/datasets/{dataset_id}/upload/complete", token,
        {
            "s3_key": instructions["s3_key"],
            "name": name,
            "file_format": "jsonl",
            "file_size_bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        },
    )
    return {
        "dataset_id": complete.get("dataset_id") or dataset_id,
        "status": complete.get("status"),
    }


def create_run(dataset_id: str, token: str, model: str) -> dict:
    return _call(
        "POST", "/autoscientist", token,
        {"dataset_id": dataset_id, "training_method": "instruction", "model": model},
    )


def get_run(run_id: str, token: str) -> dict:
    return _call("GET", f"/autoscientist/{run_id}", token)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command")
    default_train = Path("data/processed/train_sft.jsonl")

    p_plan = sub.add_parser("plan", help="offline: rows + exact run plan, no network")
    p_plan.add_argument("--train", type=Path, default=default_train)
    p_plan.add_argument("--model", default=DEFAULT_MODEL)

    sub.add_parser("models", help="read-only: list base models (needs a key)")

    p_upload = sub.add_parser("upload", help="upload the dataset, do not train")
    p_upload.add_argument("--train", type=Path, default=default_train)
    p_upload.add_argument("--name", default="naam-rerank-train")

    p_launch = sub.add_parser("launch", help="SPENDS CREDITS: create a training run")
    p_launch.add_argument("--dataset-id", required=True)
    p_launch.add_argument("--model", default=DEFAULT_MODEL)
    p_launch.add_argument("--wait", action="store_true")

    p_status = sub.add_parser("status", help="read-only: one run's state")
    p_status.add_argument("--run-id", required=True)
    p_status.add_argument("--wait", action="store_true")
    p_status.add_argument("--poll", type=int, default=60)

    p_download = sub.add_parser("download", help="stream the best checkpoint")
    p_download.add_argument("--run-id", required=True)
    p_download.add_argument("--out", type=Path, default=Path("artifacts/naam-rerank.tgz"))

    args = parser.parse_args(argv)

    if args.command in (None, "plan"):
        target = getattr(args, "train", default_train)
        payload = plan(target, getattr(args, "model", DEFAULT_MODEL))
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    token = _token()

    if args.command == "models":
        print(json.dumps(_call("GET", "/autoscientist/models", token), indent=2))
        return 0

    if args.command == "upload":
        record = upload_dataset(args.train, token, args.name)
        print(json.dumps(record, indent=2))
        print("next: launch --dataset-id", record.get("dataset_id"))
        return 0

    if args.command == "launch":
        run = create_run(args.dataset_id, token, args.model)
        print(json.dumps(run, indent=2))
        if args.wait:
            while run.get("status") in ("pending", "running", None):
                time.sleep(60)
                run = get_run(run["id"], token)
                print("status:", run.get("status"), file=sys.stderr)
        return 0

    if args.command == "status":
        run = get_run(args.run_id, token)
        while args.wait and run.get("status") in ("pending", "running", None):
            time.sleep(args.poll)
            run = get_run(args.run_id, token)
        print(json.dumps(run, indent=2))
        return 0

    if args.command == "download":
        run = get_run(args.run_id, token)
        if not run.get("download_available"):
            print(
                f"run {args.run_id} has no downloadable checkpoint "
                f"(status={run.get('status')}, error={run.get('error')})",
                file=sys.stderr,
            )
            return 1
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with _call("GET", f"/autoscientist/{args.run_id}/download", token, stream=True) as response:
            with args.out.open("wb") as handle:
                for chunk in iter(lambda: response.read(1 << 20), b""):
                    handle.write(chunk)
        print(f"wrote {args.out} ({args.out.stat().st_size / 1e6:.1f} MB)")
        return 0

    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
