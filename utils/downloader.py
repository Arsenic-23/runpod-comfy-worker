import os
import requests
import uuid
from urllib.parse import urlparse
import mimetypes

def download_input(url, destination_dir):
    """
    Downloads a file from a URL to the specified directory.
    Generated a unique filename to avoid collisions.
    Returns the filename (not the full path).
    """
    if not os.path.exists(destination_dir):
        os.makedirs(destination_dir)

    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        # Try to guess extension
        content_type = response.headers.get('content-type')
        ext = mimetypes.guess_extension(content_type)
        
        if not ext:
            # Fallback to URL parsing
            parsed = urlparse(url)
            path = parsed.path
            _, ext = os.path.splitext(path)
            
        if not ext:
            ext = ".png" # Default fallback
            
        filename = f"{uuid.uuid4()}{ext}"
        file_path = os.path.join(destination_dir, filename)
        
        with open(file_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                
        print(f"Downloaded input: {url} -> {filename}")
        return filename
        
    except Exception as e:
        print(f"Failed to download input {url}: {e}")
        raise e
