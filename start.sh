#!/bin/bash



echo "Starting Worker..."

# Setup extra model paths if MODEL_BASE_PATH is set
if [ -n "$MODEL_BASE_PATH" ]; then
    echo "Configuring extra model paths from $MODEL_BASE_PATH"
    cat > /workspace/ComfyUI/extra_model_paths.yaml <<EOF
comfyui:
    base_path: $MODEL_BASE_PATH
    checkpoints: checkpoints
    clip: clip
    clip_vision: clip_vision
    configs: configs
    controlnet: controlnet
    embeddings: embeddings
    loras: loras
    upscale_models: upscale_models
    vae: vae
EOF
fi

# Ensure we are in the right directory
cd /workspace/ComfyUI

echo "Starting ComfyUI..."
python main.py --listen 127.0.0.1 --port 8188 --force-fp16 --disable-auto-launch &

# Wait loop (IMPORTANT)
until curl -s http://127.0.0.1:8188/system_stats > /dev/null; do
  echo "Waiting for ComfyUI..."
  sleep 2
done

cd /workspace
python handler.py
