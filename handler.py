import runpod
import time
import os
import random
from utils.injector import inject_inputs
from utils.downloader import download_input
from utils.comfy_api import queue_prompt, track_progress, get_output_files
from utils.supabase_upload import upload_file
from utils.workflow_loader import load_template

def handler(job):
    """
    Main handler for RunPod Serverless.
    """
    job_input = job['input']
    
    # Logging
    print(f"Received job: {job.get('id')}")
    
    # 1. Validate Input
    template_name = job_input.get('template')
    if not template_name:
        print("Error: template name missing")
        return {"error": "template is required"}
        
    try:
        workflow_data, workflow_type, required_inputs = load_template(template_name)
        print(f"Loaded template: {template_name} ({workflow_type})")
    except Exception as e:
        print(f"Error loading template: {e}")
        return {"error": str(e)}
    
    inputs = job_input.get('inputs', {})
    
    # 1.5 Download Inputs (Images/Audio)
    # We scan inputs for known URL keys and download them to ComfyUI/input
    url_keys = ["image_url", "face_image_url", "audio_url"]
    comfy_input_dir = "/workspace/ComfyUI/input"
    
    for key in url_keys:
        if key in inputs and inputs[key].startswith("http"):
            try:
                print(f"Downloading {key}...")
                filename = download_input(inputs[key], comfy_input_dir)
                inputs[key] = filename # Replace URL with local filename for the workflow
            except Exception as e:
                return {"error": f"Failed to download {key}: {str(e)}"}

    # 11. Seed Fallback (Before validation so seed is present)
    if "seed" not in inputs:
        # Check if seed is in required_inputs (it usually is for image gen)
        # Even if not strict, providing a seed is good practice.
        inputs["seed"] = random.randint(1, 18446744073709551615)
        print(f"Generated random seed: {inputs['seed']}")
    else:
        print(f"Using provided seed: {inputs['seed']}")
        
    # 10. Template Validation Layer
    missing_inputs = []
    for req in required_inputs:
        if req not in inputs:
            missing_inputs.append(req)
            
    if missing_inputs:
        print(f"Error: Missing required inputs: {missing_inputs}")
        return {"error": f"Missing required inputs: {missing_inputs}"}
    
    # 2. Inject Inputs
    try:
        workflow_data = inject_inputs(workflow_data, inputs)
    except Exception as e:
        print(f"Input injection failed: {e}")
        return {"error": f"Input injection failed: {e}"}

    # 3. Queue Prompt
    try:
        prompt_id = queue_prompt(workflow_data)
        if not prompt_id:
            return {"error": "Failed to queue prompt to ComfyUI"}
        print(f"Queued prompt_id: {prompt_id}")
    except Exception as e:
        print(f"Error queuing prompt: {e}")
        return {"error": f"ComfyUI Queue Error: {e}"}
        
    # 4. Poll for Output
    start_time = time.time()
    # 9. Endpoint timeout settings (Video > Images)
    timeout = 600 if workflow_type == "video" else 180 
    
    history = None
    
    print("Waiting for generation...")
    while time.time() - start_time < timeout:
        history = track_progress(prompt_id)
        if history:
            break
        time.sleep(1)
        
    if not history:
        print("Timeout waiting for generation")
        return {"error": "Timeout waiting for generation"}

    # 5. Extract Outputs
    output_files = get_output_files(history)
    if not output_files:
        print("No output files generated")
        return {"error": "No output files generated"}
        
    # 6. Upload Results
    result_url = None
    for file_info in output_files:
        path = file_info['path']
        print(f"Found output file: {path}")
        
        # 7. Ensure output path matches ComfyUI (validation)
        # The path comes from comfy_api.py which uses /workspace/ComfyUI/output
        
        if os.path.exists(path):
            try:
                result_url = upload_file(path)
                print(f"Uploaded to: {result_url}")
                break
            except Exception as e:
                print(f"Upload failed: {e}")
                
    if not result_url:
        return {"error": "Failed to upload output to Supabase"}

    return {
        "status": "success",
        "type": workflow_type,
        "url": result_url,
        "seed": inputs.get("seed"),
        "template": template_name,
        "prompt_id": prompt_id
    }

runpod.serverless.start({"handler": handler})
