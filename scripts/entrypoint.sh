#!/usr/bin/env bash
set -euo pipefail

mkdir -p "${MODEL_ROOT}/checkpoints" "${MODEL_ROOT}/loras" /workspace/output

if [[ "${DOWNLOAD_MODELS:-1}" == "1" ]]; then
  /opt/venv/bin/python /opt/app/scripts/download_models.py
fi

exec /opt/venv/bin/python "${COMFYUI_PATH}/main.py" \
  --listen 0.0.0.0 \
  --port "${COMFYUI_PORT:-8188}" \
  --output-directory /workspace/output \
  --extra-model-paths-config /opt/app/extra_model_paths.yaml
