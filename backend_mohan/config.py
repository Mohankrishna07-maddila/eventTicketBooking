import os
from pathlib import Path
from dotenv import load_dotenv
from typing import cast
from supabase import create_client, Client

# Always load .env from the same directory as this file,
# regardless of where uvicorn / the process is launched from.
load_dotenv(dotenv_path=Path(__file__).parent / ".env")

SUPABASE_URL = os.getenv("SUPABASE_URL", "https://placeholder-url.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "placeholder-key")

# We create the client. If the credentials are placeholders, it won't fail to initialize, 
# but it will fail on actual requests. This is perfect for unit tests where we mock requests.
try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception as e:
    print(f"Warning: Failed to initialize Supabase client. {e}")
    supabase = cast(Client, None)
