FROM nvidia/cuda:12.8.1-cudnn-runtime-ubuntu24.04

ARG COMFYUI_COMMIT=34744cd29eacea9bbdec17e628a81c2ce0737d16
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    COMFYUI_PATH=/opt/ComfyUI \
    MODEL_ROOT=/workspace/models

RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git python3 python3-pip python3-venv wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt
RUN git clone --filter=blob:none https://github.com/Comfy-Org/ComfyUI.git \
    && cd ComfyUI \
    && git checkout "${COMFYUI_COMMIT}"

RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --upgrade pip \
    && /opt/venv/bin/pip install \
      torch==2.8.0 torchvision==0.23.0 torchaudio==2.8.0 \
      --index-url https://download.pytorch.org/whl/cu128 \
    && /opt/venv/bin/pip install -r /opt/ComfyUI/requirements.txt

COPY scripts /opt/app/scripts
COPY prompts /opt/app/prompts
COPY config/extra_model_paths.yaml /opt/app/extra_model_paths.yaml
RUN chmod +x /opt/app/scripts/entrypoint.sh

WORKDIR /opt/ComfyUI
EXPOSE 8188
ENTRYPOINT ["/opt/app/scripts/entrypoint.sh"]
