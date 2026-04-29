FROM pytorch/pytorch:2.1.2-cuda12.1-cudnn8-runtime

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

WORKDIR /workspace

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    wget \
    libgl1-mesa-glx \
    libglib2.0-0 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m pip install --upgrade pip

# Clone ComfyUI
RUN git clone https://github.com/comfyanonymous/ComfyUI.git /workspace/ComfyUI

# Install ComfyUI requirements
RUN pip install -r /workspace/ComfyUI/requirements.txt

# Install Custom Nodes
WORKDIR /workspace/ComfyUI/custom_nodes

# 1. ReActor (Face Swap)
RUN git clone https://github.com/Gourieff/comfyui-reactor-node.git \
    && cd comfyui-reactor-node \
    && pip install -r requirements.txt

# 2. ControlNet Aux
RUN git clone https://github.com/Fannovel16/comfyui_controlnet_aux.git \
    && cd comfyui_controlnet_aux \
    && pip install -r requirements.txt

# 3. Video Helper Suite
RUN git clone https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.git \
    && cd ComfyUI-VideoHelperSuite \
    && pip install -r requirements.txt

# 4. ComfyUI Impact Pack
RUN git clone https://github.com/ltdrdata/ComfyUI-Impact-Pack.git \
    && cd ComfyUI-Impact-Pack \
    && pip install -r requirements.txt

# 5. ComfyUI IPAdapter Plus
RUN git clone https://github.com/cubiq/ComfyUI_IPAdapter_plus.git

# Install Application Requirements
WORKDIR /workspace
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy Models
COPY models /workspace/ComfyUI/models

# Download Checkpoints
RUN mkdir -p /workspace/ComfyUI/models/checkpoints && \
    cd /workspace/ComfyUI/models/checkpoints && \
    wget -c https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/resolve/main/sd_xl_base_1.0.safetensors && \
    wget -c https://huggingface.co/stabilityai/stable-diffusion-xl-refiner-1.0/resolve/main/sd_xl_refiner_1.0.safetensors && \
    wget -c https://huggingface.co/stabilityai/stable-video-diffusion-img2vid/resolve/main/svd.safetensors && \
    wget -c https://huggingface.co/stabilityai/stable-video-diffusion-img2vid-xt/resolve/main/svd_xt.safetensors && \
    wget -c https://huggingface.co/runwayml/stable-diffusion-v1-5/resolve/main/v1-5-pruned-emaonly.ckpt

# Download CLIP Vision
RUN mkdir -p /workspace/ComfyUI/models/clip_vision && \
    cd /workspace/ComfyUI/models/clip_vision && \
    wget -c https://huggingface.co/stabilityai/control-lora/resolve/main/revision/clip_vision_g.safetensors

# Download Upscale Models
RUN mkdir -p /workspace/ComfyUI/models/upscale_models && \
    cd /workspace/ComfyUI/models/upscale_models && \
    wget -c https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth -O RealESRGAN_x2.pth

# Copy Worker Code
COPY handler.py /workspace/
COPY start.sh /workspace/
COPY runpod.yaml /workspace/
COPY template_registry.json /workspace/
COPY workflows /workspace/workflows
COPY utils /workspace/utils

# Expose Port
EXPOSE 8188

# Set Permissions
RUN chmod +x start.sh

# Default Command
CMD ["./start.sh"]
