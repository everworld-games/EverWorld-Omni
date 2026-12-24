"""Validate a local EverWorld-Omni-1.0 (Base or Turbo) package with the Python standard library."""

import argparse
from collections import Counter
import hashlib
import json
from math import prod
from pathlib import Path
import re


INDEX = "diffusion_pytorch_model.safetensors.index.json"
SHARDS = {f"diffusion_pytorch_model-{i:05d}-of-00015.safetensors" for i in range(1, 16)}
LICENSE_HASH = "59b99642b95ea21630e311198ddbfffbfe05aadba0c2f5d884cbdf4efcc90f44"


def check(test, message):
    if not test:
        raise ValueError(message)


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as fp:
        for chunk in iter(lambda: fp.read(4 << 20), b""):
            sha.update(chunk)
    return sha.hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_header(path, expected_keys):
    # Read only the length and JSON header. The tensor bytes stay on disk.
    with path.open("rb") as fp:
        n = int.from_bytes(fp.read(8), "little")
        check(0 < n < 4 << 20, f"Unexpected header size in {path.name}")
        header = json.loads(fp.read(n))
    header.pop("__metadata__", None)
    check(set(header) == expected_keys, f"Keys disagree with index in {path.name}")
    offset = elements = 0
    for k, spec in sorted(header.items(), key=lambda item: item[1]["data_offsets"][0]):
        count = prod(spec["shape"])
        size = {"BF16": 2, "F32": 4}[spec["dtype"]] * count
        check(spec["data_offsets"] == [offset, offset + size], f"Invalid offsets for {k}")
        elements += count
        offset += size
    check(path.stat().st_size == offset + n + 8, f"File size mismatch in {path.name}")
    return offset, elements, Counter(v["dtype"] for v in header.values())


def inspect_package(root, full=False):
    tr = root / "transformer"
    config = read_json(tr / "config.json")
    index = read_json(tr / INDEX)
    mapping = index["weight_map"]
    check(len(mapping) == 638 and set(mapping.values()) == SHARDS, "Unexpected weight map")
    check({x.name for x in tr.glob("*.safetensors")} == SHARDS, "Missing or extra shards")
    check(config["_class_name"] == "MiniMaxH3Transformer3DModel", "Unexpected transformer")
    check((config["num_layers"], config["num_refiner_layers"], config["num_attention_heads"],
           config["attention_head_dim"], config["hidden_size"]) == (50, 2, 56, 128, 5376),
          "Unexpected transformer geometry")
    graph = read_json(root / "modular_model_index.json")
    check(graph == read_json(root / "model_index.json"), "Pipeline indexes differ")
    check(graph["transformer"] == graph["transformer_ref"]
          and graph["transformer"][2]["subfolder"] == "transformer", "Expected a shared transformer")
    for key in ("vae", "audio_vae", "tokenizer", "text_encoder", "processor"):
        component = graph[key][2]
        check(component["pretrained_model_name_or_path"] == "MiniMaxAI/MiniMax-H3"
              and component["subfolder"] == key, f"Unexpected shared component {key}")
    stochastic_flags = []
    for name, shift in (("scheduler", 12), ("audio_scheduler", 3)):
        scheduler = read_json(root / name / "scheduler_config.json")
        check(scheduler["_class_name"] == "MiniMaxH3Scheduler" and scheduler["shift"] == shift
              and graph[name][2]["subfolder"] == name, f"Unexpected {name} configuration")
        if scheduler.get("stochastic_sampling"):
            check(scheduler.get("shift_provided_sigmas") is True, f"{name} must shift the Turbo sigma grid")
        stochastic_flags.append(bool(scheduler.get("stochastic_sampling", False)))
    check(len(set(stochastic_flags)) == 1, "Video and audio schedulers disagree on stochastic_sampling")
    variant = "turbo" if stochastic_flags[0] else "base"
    source = graph["transformer"][2].get("pretrained_model_name_or_path")
    repos = {"EverWorld/EverWorld-Omni-1.0": "base", "EverWorld/EverWorld-Omni-1.0-Turbo": "turbo"}
    check(repos.get(source, variant) == variant, "The transformer and scheduler variants disagree")
    check(digest(root / "LICENSE") == LICENSE_HASH, "Unexpected H3 license")
    check("MiniMax H3 Community License Agreement" in (root / "NOTICE").read_text(), "Missing notice")
    hashes = {}
    for line in (tr / "SHA256SUMS").read_text().splitlines():
        sha, name = line.split()
        check(name in SHARDS and name not in hashes and re.fullmatch("[0-9a-f]{64}", sha),
              "Invalid entry in transformer/SHA256SUMS")
        hashes[name] = sha
    check(hashes.keys() == SHARDS, "Incomplete SHA256SUMS")
    shards, types = [], Counter()
    data_bytes = params = 0
    for name in sorted(hashes):
        path = tr / name
        keys = {k for k, s in mapping.items() if s == name}
        size, count, dtypes = check_header(path, keys)
        types.update(dtypes)
        data_bytes += size
        params += count
        if full:
            check(digest(path) == hashes[name], f"SHA-256 mismatch in {name}")
        shards.append(dict(name=name, bytes=path.stat().st_size, keys=len(keys), sha256=hashes[name]))
    check(data_bytes == index["metadata"]["total_size"] == 66_280_430_080, "Tensor byte count differs")
    check(params == 33_122_992_896 and types == {"F32": 12, "BF16": 626}, "Precision or parameter count differs")
    return dict(shards=shards, total_bytes=sum(s["bytes"] for s in shards), parameters=params,
                tensor_bytes=data_bytes, keys=len(mapping), dtypes=dict(types), variant=variant)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Model package containing transformer/ and both schedulers")
    parser.add_argument("--sha256", action="store_true", help="Read all 66.28 GB to compare shard hashes")
    args = parser.parse_args()
    result = inspect_package(args.root, full=args.sha256)
    label = "Turbo (6-step)" if result["variant"] == "turbo" else "Base (50-step)"
    print(f"{label} · {len(result['shards'])} shards · {result['keys']} keys · {result['total_bytes']:,} bytes")
    print("Shard hashes verified." if args.sha256 else "Headers and manifest verified. Shard hashes not recomputed.")
