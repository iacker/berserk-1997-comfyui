FROM runpod/pytorch:2.8.0-py3.11-cuda12.8.1-cudnn-devel-ubuntu22.04

ARG COMFYUI_COMMIT=34744cd29eacea9bbdec17e628a81c2ce0737d16
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    COMFYUI_PATH=/opt/ComfyUI \
    MODEL_ROOT=/workspace/models

WORKDIR /opt
RUN git clone --filter=blob:none https://github.com/Comfy-Org/ComfyUI.git \
    && cd ComfyUI \
    && git checkout "${COMFYUI_COMMIT}"

RUN python -m pip install -r /opt/ComfyUI/requirements.txt

COPY scripts /opt/app/scripts
COPY prompts /opt/app/prompts
COPY config/extra_model_paths.yaml /opt/app/extra_model_paths.yaml
RUN chmod +x /opt/app/scripts/entrypoint.sh

WORKDIR /opt/ComfyUI
EXPOSE 8188
CMD ["/opt/app/scripts/entrypoint.sh"]
