import requests
import time
import json
import os

COMFY_URL = "http://127.0.0.1:8188"

def queue_prompt(workflow_json):
    """
    Queues a workflow JSON to ComfyUI.
    Returns the prompt_id.
    """
    p = {"prompt": workflow_json}
    try:
        response = requests.post(f"{COMFY_URL}/prompt", json=p)
        response.raise_for_status()
        return response.json()["prompt_id"]
    except Exception as e:
        print(f"Error queuing prompt: {e}")
        return None

def track_progress(prompt_id):
    """
    Polls the history endpoint for the prompt_id until completed.
    Returns tracking info (outputs).
    """
    while True:
        try:
            response = requests.get(f"{COMFY_URL}/history/{prompt_id}")
            response.raise_for_status()
            data = response.json()
            
            if prompt_id in data:
                return data[prompt_id]
                
            time.sleep(0.5)
        except Exception as e:
            print(f"Error checking history: {e}")
            time.sleep(1)

def get_output_files(history_data):
    """
    Extracts output filenames from the history data.
    Looks for SaveImage or SaveVideo nodes.
    Returns absolute paths to the files.
    """
    outputs = history_data.get("outputs", {})
    files = []
    
    output_dir = os.path.abspath("/workspace/ComfyUI/output")
    
    for node_id, output in outputs.items():
        if "images" in output:
            for img in output["images"]:
                filename = img.get("filename")
                subfolder = img.get("subfolder", "")
                type_ = img.get("type", "output")
                
                if type_ == "output":
                    path = os.path.join(output_dir, subfolder, filename)
                    files.append({"type": "image", "path": path})
        
        if "gifs" in output:
            for vid in output["gifs"]:
                filename = vid.get("filename")
                subfolder = vid.get("subfolder", "")
                path = os.path.join(output_dir, subfolder, filename)
                files.append({"type": "video", "path": path})
        
        if "videos" in output:
            for vid in output["videos"]:
                filename = vid.get("filename")
                subfolder = vid.get("subfolder", "")
                path = os.path.join(output_dir, subfolder, filename)
                files.append({"type": "video", "path": path})

    return files

def check_server_ready():
    """
    Checks if ComfyUI is ready by pinging /system_stats.
    """
    try:
        response = requests.get(f"{COMFY_URL}/system_stats", timeout=1)
        return response.status_code == 200
    except:
        return False
