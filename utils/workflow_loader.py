import json
import os

REGISTRY_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "template_registry.json")
WORKFLOWS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "workflows")

def load_template(template_name):
    """
    Loads a template's workflow JSON from the registry.
    """
    if not os.path.exists(REGISTRY_PATH):
        raise FileNotFoundError("template_registry.json not found")
        
    with open(REGISTRY_PATH, "r") as f:
        registry = json.load(f)
        
    if template_name not in registry:
        raise ValueError(f"Template '{template_name}' not found in registry")
        
    template_info = registry[template_name]
    workflow_file = template_info.get("workflow")
    
    workflow_path = os.path.join(WORKFLOWS_DIR, workflow_file)
    if not os.path.exists(workflow_path):
        raise FileNotFoundError(f"Workflow file '{workflow_file}' not found")
        
    with open(workflow_path, "r") as f:
        workflow_data = json.load(f)
        
    return workflow_data, template_info.get("type"), template_info.get("inputs", [])
