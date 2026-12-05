"""Fuse a PEFT LoRA checkpoint into plain base weights, without torch.

Why this exists: `mlx_lm`'s adapter loader reads its own format
(`adapters.safetensors` with `lora_a`/`lora_b` and an mlx `adapter_config.json`),
while Adaption hands back a PEFT adapter (`adapter_model.safetensors` with
`...lora_A.weight` / `...lora_B.weight`). Pointing `mlx_lm` at the PEFT files
does not fail: it loads zero adapter tensors and quietly scores the base model,
which would report the base model's accuracy as the tuned model's. That is the
exact mislabelling this repo refuses to do.

So the adapter is applied here, arithmetically, on the fp16 weights:

    W' = W + (alpha / r) * (B @ A)

PEFT stores ``lora_A`` as ``[r, in]`` and ``lora_B`` as ``[out, r]``, so ``B @ A``
is ``[out, in]`` like the base linear weight. Everything is computed in fp32 and
cast back to the base dtype.

Every adapter pair must match a base tensor and vice versa: an unmatched pair
raises instead of being dropped, because a partially fused model is not the
checkpoint that was trained. Run ``quantize`` afterwards (``mlx_lm.convert -q``)
to score it with the same pipeline as the base arm.

This runs under a Python that has `mlx` (the same one as `mlx_lm`), not under the
repo's stdlib-only harness.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Sequence

ADAPTER_SUFFIXES = (".lora_A.weight", ".lora_B.weight")
HF_PREFIXES = ("base_model.model.", "base_model.")


def normalize_key(name: str) -> str:
    """Map a PEFT module key onto the base checkpoint's tensor name."""
    for prefix in HF_PREFIXES:
        if name.startswith(prefix):
            name = name[len(prefix):]
            break
    # Qwen3.5 stores the text tower under model.language_model; mlx_lm's own
    # sanitize maps that to language_model.model, so do the same here.
    if name.startswith("model.language_model."):
        name = "language_model.model." + name[len("model.language_model."):]
    return name


def resolve_module(module: str, weight_names) -> str | None:
    """Find the base tensor a PEFT module key refers to.

    The same text tower is spelled two ways depending on who saved the file:
    PEFT checkpoints keep ``language_model.model.`` while the HF base keeps
    ``model.language_model.``. Try both before declaring a module unmatched.
    """
    candidates = [module]
    if module.startswith("language_model.model."):
        candidates.append("model.language_model." + module[len("language_model.model."):])
    if module.startswith("model.language_model."):
        candidates.append("language_model.model." + module[len("model.language_model."):])
    for candidate in candidates:
        if f"{candidate}.weight" in weight_names:
            return candidate
    return None


def load_base(base: Path) -> tuple[dict, dict]:
    import mlx.core as mx  # noqa: PLC0415 - only this tool needs mlx

    index_path = base / "model.safetensors.index.json"
    weights: dict = {}
    if index_path.exists():
        index = json.loads(index_path.read_text(encoding="utf-8"))
        for shard in sorted(set(index["weight_map"].values())):
            weights.update(mx.load(str(base / shard)))
    else:
        weights.update(mx.load(str(base / "model.safetensors")))
    if not weights:
        raise SystemExit(f"no tensors loaded from {base}")
    return weights, json.loads((base / "config.json").read_text(encoding="utf-8"))


def fuse_weights(weights: dict, adapter_dir: Path) -> dict:
    """Return fused weights plus a count of applied pairs, or raise."""
    import mlx.core as mx  # noqa: PLC0415

    config_path = adapter_dir / "adapter_config.json"
    if not config_path.exists():
        raise SystemExit(f"{adapter_dir} has no adapter_config.json (not a PEFT adapter)")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    rank = config.get("r")
    alpha = config.get("lora_alpha", rank)
    if not rank:
        raise SystemExit(f"{config_path} has no r")
    scale = float(alpha) / float(rank)

    matches = sorted(adapter_dir.rglob("*adapter_model*.safetensors"))
    if not matches:
        matches = sorted(adapter_dir.rglob("*.safetensors"))
    if not matches:
        raise SystemExit(f"{adapter_dir} has no adapter safetensors")
    adapter: dict = {}
    for shard in matches:
        adapter.update(mx.load(str(shard)))

    pairs: dict[str, dict] = {}
    for key in adapter:
        for suffix in ADAPTER_SUFFIXES:
            if key.endswith(suffix):
                module = normalize_key(key[: -len(suffix)])
                side = "a" if suffix.startswith(".lora_A") else "b"
                pairs.setdefault(module, {})[side] = adapter[key]
                break

    incomplete = [m for m, sides in pairs.items() if set(sides) != {"a", "b"}]
    if incomplete:
        raise SystemExit(f"adapter modules missing a side: {incomplete[:5]}")
    if not pairs:
        raise SystemExit("no lora_A/lora_B pairs found in the adapter")

    resolved: dict[str, dict] = {}
    unknown = []
    for module, sides in pairs.items():
        target = resolve_module(module, weights)
        if target is None:
            unknown.append(module)
            continue
        resolved[target] = sides
    if unknown:
        sample = sorted(weights)[:3]
        raise SystemExit(
            f"{len(unknown)} adapter modules have no base tensor, e.g. {unknown[:3]}; "
            f"base tensors look like {sample}"
        )
    pairs = resolved

    for module, sides in pairs.items():
        name = f"{module}.weight"
        base_weight = weights[name]
        delta = (sides["b"].astype(mx.float32) @ sides["a"].astype(mx.float32)) * scale
        fused = base_weight.astype(mx.float32) + delta
        weights[name] = fused.astype(base_weight.dtype)

    # A no-op fuse would score the base model and mislabel it as the checkpoint.
    probe = pairs[sorted(pairs)[0]]
    same = bool(mx.array_equal(probe["a"], mx.zeros_like(probe["a"])))
    if same:
        raise SystemExit("first adapter A matrix is all zeros; refusing a no-op fuse")

    return {"weights": weights, "pairs_applied": len(pairs), "scale": scale, "rank": rank}


def write_fused(weights: dict, base: Path, out: Path) -> None:
    import mlx.core as mx  # noqa: PLC0415

    out.mkdir(parents=True, exist_ok=True)
    for item in base.iterdir():
        if item.suffix == ".safetensors" or item.name.endswith(".index.json"):
            continue
        if item.is_file():
            shutil.copy2(item, out / item.name)
    mx.save_safetensors(str(out / "model.safetensors"), weights)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True, help="fp16/bf16 base model dir")
    parser.add_argument("--adapter", type=Path, required=True, help="PEFT adapter dir")
    parser.add_argument("--out", type=Path, required=True, help="fused model dir")
    args = parser.parse_args(argv)

    weights, _ = load_base(args.base)
    result = fuse_weights(weights, args.adapter)
    write_fused(result["weights"], args.base, args.out)
    print(
        json.dumps(
            {
                "out": str(args.out),
                "pairs_applied": result["pairs_applied"],
                "rank": result["rank"],
                "scale": result["scale"],
                "tensors": len(result["weights"]),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
