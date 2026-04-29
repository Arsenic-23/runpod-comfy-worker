# RunPod ComfyUI Serverless Worker

A scalable, serverless worker designed to execute ComfyUI workflows on [RunPod](https://www.runpod.io/). This project wraps a full ComfyUI installation into a serverless API endpoint, allowing you to trigger complex AI image and video generation tasks dynamically via JSON requests. Results are automatically uploaded to Supabase storage.

## 🚀 Features

- **Serverless Architecture**: Built on the `runpod` serverless Python SDK for auto-scaling deployments.
- **Dynamic Workflows**: Uses a `template_registry.json` system to easily map API requests to specific ComfyUI workflow JSON files.
- **Auto-Downloading**: Automatically downloads source images and audio from URLs provided in the API payload before executing the workflow.
- **Cloud Storage Integration**: Automatically uploads the generated output (images/videos) to Supabase Storage and returns a public URL.
- **Pre-configured Models**: The Docker setup automatically downloads essential models including SDXL, Stable Video Diffusion (SVD), SD 1.5, CLIP Vision, and RealESRGAN.

## 📦 Included Custom Nodes

The worker comes pre-installed with several powerful ComfyUI custom nodes:
- [ReActor Node](https://github.com/Gourieff/comfyui-reactor-node) (Face Swapping)
- [ControlNet Aux](https://github.com/Fannovel16/comfyui_controlnet_aux)
- [Video Helper Suite](https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite)
- [ComfyUI Impact Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack)
- [IPAdapter Plus](https://github.com/cubiq/ComfyUI_IPAdapter_plus)

## 📋 Supported Workflows

The following templates are registered out of the box (configured in `template_registry.json`):

| Template Name | Type  | Required Inputs |
| ------------- | ----- | --------------- |
| `txt2img`     | Image | `prompt`, `negative_prompt`, `seed` |
| `img2img`     | Image | `prompt`, `negative_prompt`, `image_url`, `seed` |
| `txt2vid`     | Video | `prompt`, `negative_prompt`, `seed` |
| `img2vid`     | Video | `image_url`, `seed` |
| `upscale`     | Image | `image_url` |

## 🛠️ Setup & Deployment

### 1. Environment Variables
You will need to set up the following environment variables (e.g., in your RunPod endpoint configuration or a `.env` file for local testing):
- `SUPABASE_URL`: Your Supabase project URL.
- `SUPABASE_KEY`: Your Supabase API key (service role or anon depending on your bucket policies).

### 2. Building the Docker Image
To deploy this on RunPod, you need to build the Docker image and push it to a container registry (like Docker Hub or GitHub Container Registry).

```bash
docker build -t your-username/runpod-comfy-worker:latest .
docker push your-username/runpod-comfy-worker:latest
```

### 3. Deploying to RunPod
1. Go to your RunPod dashboard.
2. Navigate to **Serverless** > **Endpoints** > **New Endpoint**.
3. Select your GPU requirements.
4. Set the **Container Image** to the image you just pushed (`your-username/runpod-comfy-worker:latest`).
5. Add your Environment Variables.
6. Deploy!

## 💻 API Usage

Once deployed, you can send HTTP POST requests to your RunPod Serverless endpoint. 

### Example: Text to Image

```json
{
  "input": {
    "template": "txt2img",
    "inputs": {
      "prompt": "A futuristic cyberpunk city at night, neon lights, 4k resolution, masterpiece",
      "negative_prompt": "blurry, low quality, distorted",
      "seed": 123456789
    }
  }
}
```

### Example: Image to Video

```json
{
  "input": {
    "template": "img2vid",
    "inputs": {
      "image_url": "https://example.com/path/to/your/input_image.jpg",
      "seed": 987654321
    }
  }
}
```

### Expected Response

```json
{
  "status": "success",
  "type": "image",
  "url": "https://your-supabase-url.supabase.co/storage/v1/object/public/bucket/output_image.png",
  "seed": 123456789,
  "template": "txt2img",
  "prompt_id": "comfy-queue-id"
}
```

## 📁 Project Structure

```
.
├── Dockerfile                # Defines the container environment, installs ComfyUI & dependencies
├── handler.py                # Main RunPod Serverless entry point
├── start.sh                  # Startup script (boots ComfyUI and then the handler)
├── template_registry.json    # Maps API template names to workflow files and required inputs
├── requirements.txt          # Python dependencies
├── workflows/                # Directory containing your ComfyUI JSON workflows
└── utils/                    # Helper scripts for injection, downloading, API communication, etc.
```

## 🤝 Contributing
Feel free to open issues or submit pull requests. If you want to add a new workflow, simply place your ComfyUI exported JSON into the `workflows/` directory and map it in `template_registry.json`.
