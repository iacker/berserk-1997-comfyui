#!/usr/bin/env python3
"""Terminate the RunPod pod recorded by deploy_runpod.py."""
import argparse
import json
import os
from pathlib import Path
import urllib.parse
import urllib.request


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", type=Path, default=Path(".runpod-pod.json"))
    args = parser.parse_args()
    key = os.environ.get("RUNPOD_API_KEY")
    if not key:
        raise SystemExit("RUNPOD_API_KEY is required")
    pod_id = json.loads(args.state.read_text())["id"]
    url = "https://api.runpod.io/graphql?api_key=" + urllib.parse.quote(key)
    query = "mutation($id:String!){podTerminate(input:{podId:$id})}"
    request = urllib.request.Request(
        url,
        data=json.dumps({"query": query, "variables": {"id": pod_id}}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "berserk-1997-comfyui/1.0"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError(json.dumps(result["errors"]))
    print(json.dumps({"terminated": pod_id}))


if __name__ == "__main__":
    main()
