#!/usr/bin/env python3
"""Download and verify the exact open-weight model files used by the demo."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import tempfile
import urllib.request

MODELS = (
    {
        "path": "checkpoints/Illustrious-XL-v0.1.safetensors",
        "url": "https://huggingface.co/OnomaAIResearch/Illustrious-xl-early-release-v0/resolve/main/Illustrious-XL-v0.1.safetensors?download=true",
        "size": 6_938_040_760,
        "sha256": None,
    },
    {
        "path": "loras/BerserkILLUSTRIOUS.safetensors",
        "url": "https://huggingface.co/75dhsx/NeoWave/resolve/main/BerserkILLUSTRIOUS.safetensors?download=true",
        "size": 228_462_356,
        "sha256": "1171cd281d6848278c379007567deab8eeb114a8214a49cbb854a9d41d7441c9",
    },
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def valid(path: Path, expected_size: int, expected_hash: str | None) -> bool:
    return path.is_file() and path.stat().st_size == expected_size and (
        expected_hash is None or sha256(path) == expected_hash
    )


def download(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "berserk-1997-comfyui/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response, tempfile.NamedTemporaryFile(
        dir=destination.parent, prefix=destination.name + ".", delete=False
    ) as output:
        temporary = Path(output.name)
        while chunk := response.read(8 * 1024 * 1024):
            output.write(chunk)
    temporary.replace(destination)


def main() -> None:
    root = Path(os.environ.get("MODEL_ROOT", "/workspace/models"))
    for model in MODELS:
        path = root / model["path"]
        if valid(path, model["size"], model["sha256"]):
            print(f"verified: {path}")
            continue
        print(f"downloading: {path}")
        download(model["url"], path)
        if not valid(path, model["size"], model["sha256"]):
            raise RuntimeError(f"verification failed: {path}")
        print(f"verified: {path}")


if __name__ == "__main__":
    main()
