# Berserk 1997 ComfyUI on RunPod

A reproducible GPU pipeline for generating 1990s dark-fantasy anime illustrations with ComfyUI, Illustrious XL and a Berserk 1997 style LoRA.

The visual theme is the demo. The technical goal is a portable image inference workload with Docker, CUDA, reproducible prompts, GPU deployment and a path toward Kubernetes observability.

## Gallery

| Guts | Guts on the throne |
|---|---|
| ![Guts](examples/guts.png) | ![Guts on a castle throne](examples/guts-throne.png) |

| Griffith at midnight | Griffith in the rain |
|---|---|
| ![Griffith under a full moon](examples/griffith-midnight.png) | ![Griffith under a starry rainy sky](examples/griffith-starry-rain.png) |

## Architecture

```mermaid
flowchart LR
    A[GitHub repository] --> B[GitHub Actions]
    B --> C[Public GHCR image]
    C --> D[Warm RunPod GPU]
    F[Persistent model volume] --> D
    D --> E[ComfyUI API]
    E --> G[Generated PNG]
```

The container pins ComfyUI and the CUDA/PyTorch stack. Model weights stay outside the image on `/workspace/models`, so application rebuilds do not republish several gigabytes of weights.

## Fast generation path

The warm path keeps the model in VRAM and reaches ComfyUI through one persistent SSH tunnel:

```text
client → local API tunnel → warm ComfyUI worker → output image
```

This removes repeated SSH setup, model downloads and cold starts from each request. Simple warm generations complete in a few seconds on the tested GPU. Complex multi-character scenes remain less reliable than portraits.

## Included scenes

```bash
python /opt/app/scripts/generate.py guts
python /opt/app/scripts/generate.py griffith
python /opt/app/scripts/generate.py castle-battle
```

Prompts, dimensions and deterministic seeds live in [`prompts/scenes.json`](prompts/scenes.json). The reusable portrait structure used for the Griffith midnight image is documented in [`prompts/portrait-template.md`](prompts/portrait-template.md).

## RunPod

Export the API key without committing it:

```bash
export RUNPOD_API_KEY=...
python scripts/deploy_runpod.py
```

The deployment script creates one budget-capped GPU pod, waits for its ports and records non-secret runtime state in `.runpod-pod.json`. The container downloads and verifies model files on first boot.

Terminate the pod after copying outputs:

```bash
python scripts/terminate_runpod.py
```

## Container

```bash
docker pull ghcr.io/iacker/berserk-1997-comfyui:latest
```

The image targets `linux/amd64` NVIDIA hosts. GitHub Actions tests the workflow code, builds the image from `main` and publishes it to GHCR.

## Verified GPU experiment

The published GHCR container was tested end to end on RunPod NVIDIA GPUs:

- CUDA available through PyTorch
- ComfyUI API returned HTTP 200
- model and LoRA loaded from `/workspace/models`
- deterministic image generation succeeded
- output PNG recovered locally
- warm single-character generation reduced to a few seconds through the direct API path

The first complete setup and manual generation consumed $0.4537. This is evidence from one experiment, not a stable pricing promise.

## Models and licensing

The repository does not redistribute model weights or training data.

- [Illustrious XL v0.1](https://huggingface.co/OnomaAIResearch/Illustrious-xl-early-release-v0)
- [Berserk 1997 style LoRA](https://civitai.com/models/755564/berserk-1997-style-ilxl-ponyxl)

Review each model and LoRA license before commercial use. This is an unofficial technical and fan-art experiment and is not affiliated with Kentaro Miura, Studio Gaga, Hakusensha or the anime rights holders.

## Development

```bash
python -m unittest discover -s tests -v
bash -n scripts/entrypoint.sh
docker build --check .
```

The code is MIT licensed. Model weights and generated character imagery retain their respective third-party rights and licenses.
