"""
config.py
---------
Loads configuration from environment variables (via a local .env file).
Keeping this in its own module means every other file just does
`from config import SUPABASE_URL, SUPABASE_KEY` instead of repeating
os.getenv() calls everywhere.

IMPORTANT: create a `.env` file (copy `.env.example`) with your real
Supabase Project URL and anon key before running the server. Never commit
the real `.env` file — it's already in .gitignore.
"""

import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
PORT = int(os.getenv("PORT", "8000"))

if not SUPABASE_URL or not SUPABASE_KEY:
    print(
        "⚠️  WARNING: SUPABASE_URL and/or SUPABASE_KEY are not set. "
        "Copy .env.example to .env and fill in your Supabase project "
        "credentials before calling any /auth or /protected routes."
    )
