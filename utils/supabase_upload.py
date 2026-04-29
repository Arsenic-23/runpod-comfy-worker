from supabase import create_client
import os
import mimetypes

def upload_file(file_path):
    """
    Uploads a file to Supabase Storage.
    Returns the public URL.
    """
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    bucket = os.environ.get("SUPABASE_BUCKET")

    if not all([url, key, bucket]):
        print("Supabase credentials missing.")
        return None

    try:
        supabase = create_client(url, key)
        
        filename = os.path.basename(file_path)
        content_type, _ = mimetypes.guess_type(file_path)
        
        with open(file_path, "rb") as f:
            destination = f"outputs/{filename}"
            
            # Upsert
            response = supabase.storage.from_(bucket).upload(
                path=destination,
                file=f,
                file_options={"content-type": content_type, "upsert": "true"}
            )
            
            public_url = f"{url}/storage/v1/object/public/{bucket}/{destination}"
            return public_url
            
    except Exception as e:
        print(f"Supabase upload failed: {e}")
        return None
