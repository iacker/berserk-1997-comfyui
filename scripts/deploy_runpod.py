#!/usr/bin/env python3
"""Create one budget-capped RunPod pod from the public GHCR image."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import secrets
import time
import urllib.parse
import urllib.request

API = "https://api.runpod.io/graphql"


def gql(key: str, query: str, variables: dict | None = None) -> dict:
    url = API + "?api_key=" + urllib.parse.quote(key)
    request = urllib.request.Request(
        url,
        data=json.dumps({"query": query, "variables": variables or {}}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "berserk-1997-comfyui/1.0"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError(json.dumps(result["errors"]))
    return result["data"]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gpu", default="NVIDIA GeForce RTX 4090")
    parser.add_argument("--cloud", choices=("SECURE", "COMMUNITY"), default="SECURE")
    parser.add_argument("--max-cost", type=float, default=0.80)
    parser.add_argument("--image", default="ghcr.io/iacker/berserk-1997-comfyui:latest")
    parser.add_argument("--name", default="berserk-1997-comfyui")
    parser.add_argument("--state", type=Path, default=Path(".runpod-pod.json"))
    args = parser.parse_args()

    key = os.environ.get("RUNPOD_API_KEY")
    if not key:
        raise SystemExit("RUNPOD_API_KEY is required")
    public_key = Path.home().joinpath(".ssh/id_ed25519.pub").read_text().strip()

    existing = gql(key, "query { myself { pods { id name desiredStatus costPerHr } } }")["myself"]["pods"]
    pod = next((item for item in existing if item.get("name") == args.name), None)
    if pod is None:
        mutation = """mutation($input: PodFindAndDeployOnDemandInput!) {
          podFindAndDeployOnDemand(input:$input) {
            id name costPerHr desiredStatus volumeInGb containerDiskInGb
          }
        }"""
        variables = {"input": {
            "cloudType": args.cloud,
            "gpuCount": 1,
            "gpuTypeId": args.gpu,
            "name": args.name,
            "imageName": args.image,
            "containerDiskInGb": 30,
            "volumeInGb": 25,
            "volumeMountPath": "/workspace",
            "ports": "8188/http,22/tcp",
            "minVcpuCount": 4,
            "minMemoryInGb": 16,
            "env": [
                {"key": "PUBLIC_KEY", "value": public_key},
                {"key": "JUPYTER_PASSWORD", "value": secrets.token_urlsafe(18)},
                {"key": "DOWNLOAD_MODELS", "value": "1"},
            ],
        }}
        pod = gql(key, mutation, variables)["podFindAndDeployOnDemand"]

    if float(pod.get("costPerHr") or 0) > args.max_cost:
        gql(key, "mutation($id:String!){podTerminate(input:{podId:$id})}", {"id": pod["id"]})
        raise SystemExit(f"terminated over-budget pod at ${pod['costPerHr']}/h")

    query = "query($id:String!){pod(input:{podId:$id}){runtime{ports{ip isIpPublic privatePort publicPort type}}}}"
    ports = []
    for _ in range(30):
        runtime = gql(key, query, {"id": pod["id"]})["pod"].get("runtime") or {}
        ports = runtime.get("ports") or []
        if ports:
            break
        time.sleep(10)
    if not ports:
        gql(key, "mutation($id:String!){podTerminate(input:{podId:$id})}", {"id": pod["id"]})
        raise SystemExit("pod produced no runtime ports after 5 minutes and was terminated")
    state = {"id": pod["id"], "name": pod["name"], "costPerHr": pod["costPerHr"], "ports": ports}
    args.state.write_text(json.dumps(state, indent=2) + "\n")
    print(json.dumps(state, indent=2))


if __name__ == "__main__":
    main()
