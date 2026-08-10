#!/usr/bin/env python3
"""Submit a named Berserk 1997 scene to the ComfyUI HTTP API."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import time
import urllib.request

NEGATIVE = "worst quality, low quality, lowres, modern glossy anime, 3d, photorealistic, CGI, text, watermark, logo, extra fingers, missing fingers, bad hands, bad anatomy, deformed, duplicate, blurry"


def graph(scene: dict, prefix: str) -> dict:
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "Illustrious-XL-v0.1.safetensors"}},
        "2": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": "BerserkILLUSTRIOUS.safetensors", "strength_model": 0.9, "strength_clip": 0.9}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 1], "text": scene["prompt"]}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 1], "text": NEGATIVE}},
        "5": {"class_type": "EmptyLatentImage", "inputs": {"width": scene["width"], "height": scene["height"], "batch_size": 1}},
        "6": {"class_type": "KSampler", "inputs": {"model": ["2", 0], "positive": ["3", 0], "negative": ["4", 0], "latent_image": ["5", 0], "seed": scene["seed"], "steps": 28, "cfg": 6.0, "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 1.0}},
        "7": {"class_type": "VAEDecode", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}},
        "8": {"class_type": "SaveImage", "inputs": {"images": ["7", 0], "filename_prefix": prefix}},
    }


def request(base_url: str, path: str, data: dict | None = None) -> dict:
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(base_url.rstrip("/") + path, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.load(response)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("scene", choices=("guts", "griffith", "castle-battle"))
    parser.add_argument("--url", default="http://127.0.0.1:8188")
    parser.add_argument("--prompts", type=Path, default=Path("/opt/app/prompts/scenes.json"))
    args = parser.parse_args()
    scene = json.loads(args.prompts.read_text())[args.scene]
    prompt_id = request(args.url, "/prompt", {"prompt": graph(scene, f"berserk1997_{args.scene}")})["prompt_id"]
    print(f"prompt_id={prompt_id}", flush=True)
    for _ in range(180):
        history = request(args.url, "/history/" + prompt_id)
        if prompt_id in history:
            item = history[prompt_id]
            if item.get("status", {}).get("status_str") == "error":
                raise RuntimeError(json.dumps(item["status"]))
            images = item.get("outputs", {}).get("8", {}).get("images", [])
            if images:
                print(json.dumps({"status": "success", "image": images[0]}))
                return
        time.sleep(5)
    raise TimeoutError("generation did not finish in 15 minutes")


if __name__ == "__main__":
    main()
