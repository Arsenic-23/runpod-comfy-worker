import json

def inject_inputs(workflow_data, inputs):
    """
    Injects inputs into the workflow JSON based on placeholders.
    Supports dynamic injection into unknown community workflows.
    """
    if isinstance(workflow_data, str):
        workflow_data = json.loads(workflow_data)

    input_map = {
        "prompt": "PROMPT",
        "negative_prompt": "NEG_PROMPT",
        "seed": "SEED",
        "image_url": "IMAGE_URL",
        "face_image_url": "FACE_IMAGE_URL",
        "audio_url": "AUDIO_URL",
        "upscale_factor": "UPSCALE_FACTOR",
        "mask_url": "MASK_URL"
    }

    def replace_values(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(v, (dict, list)):
                    replace_values(v)
                elif isinstance(v, str):
                   for input_key, placeholder in input_map.items():
                       if placeholder in v:
                            if input_key in inputs:
                                if v == placeholder:
                                    obj[k] = inputs[input_key]
                                else:
                                    obj[k] = v.replace(placeholder, str(inputs[input_key]))
        
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                if isinstance(item, (dict, list)):
                    replace_values(item)
                elif isinstance(item, str):
                     for input_key, placeholder in input_map.items():
                       if placeholder in item:
                            if input_key in inputs:
                                if item == placeholder:
                                    obj[i] = inputs[input_key]
                                else:
                                    obj[i] = item.replace(placeholder, str(inputs[input_key]))

    replace_values(workflow_data)
    
    replace_values(workflow_data)

    for node_id, node in workflow_data.items():
        if "class_type" not in node:
            continue
            
        class_type = node.get("class_type")
        inputs_dict = node.get("inputs", {})

        if class_type == "CLIPTextEncode" or class_type == "CLIPTextEncodeSDXL":
            if "prompt" in inputs and isinstance(inputs_dict.get("text"), str) and inputs_dict["text"] == "PROMPT":
                 inputs_dict["text"] = inputs["prompt"]
            if "negative_prompt" in inputs and isinstance(inputs_dict.get("text"), str) and inputs_dict["text"] == "NEG_PROMPT":
                 inputs_dict["text"] = inputs["negative_prompt"]
                 
                 inputs_dict["text"] = inputs["negative_prompt"]
                 
        if class_type in ["KSampler", "KSamplerAdvanced"]:
            if "seed" in inputs:
                target_value = inputs["seed"]
                # Handle 'seed' input
                if "seed" in inputs_dict:
                    val = inputs_dict["seed"]
                    if isinstance(val, str) and val == "SEED":
                        inputs_dict["seed"] = target_value
                    elif isinstance(val, int): # If it's a number, we might force it if it looks like a placeholder or just always overwrite if 'seed' is in inputs?
                        # For safety, only overwrite if it is a known placeholder value or explicit "SEED" string
                        # But simpler: if the user sends a seed, they probably want to use it.
                        # Let's stick to the pattern: Only replace if it matches "SEED"
                        pass
                
                # Handle 'noise_seed' input (for KSamplerAdvanced)
                if "noise_seed" in inputs_dict:
                     val = inputs_dict["noise_seed"]
                     if isinstance(val, str) and val == "SEED":
                         inputs_dict["noise_seed"] = target_value

        if class_type == "LoadImage":
            if "image_url" in inputs:
                if isinstance(inputs_dict.get("image"), str) and inputs_dict["image"] == "IMAGE_URL":
                    inputs_dict["image"] = inputs["image_url"]

        if class_type == "LoadAudio":
             if "audio_url" in inputs and isinstance(inputs_dict.get("audio"), str) and inputs_dict["audio"] == "AUDIO_URL":
                inputs_dict["audio"] = inputs["audio_url"]

    return workflow_data
