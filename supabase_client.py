"""
supabase_client.py
-------------------
Creates a single shared Supabase client instance using the credentials
from config.py. Every route imports `supabase` from here rather than
creating a new client each time.
"""

from supabase import create_client, Client
from config import SUPABASE_URL, SUPABASE_KEY

supabase: Client = create_client(
    SUPABASE_URL or "https://xyzcompany.supabase.co",
    SUPABASE_KEY or "placeholder-key",
)
