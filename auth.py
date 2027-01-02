import os

import httpx
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()
SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_KEY"]


def new_client():
    # A fresh client each time, so users never share a session
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def check_connection():
    response = httpx.get(
        f"{SUPABASE_URL}/auth/v1/settings",
        headers={"apikey": SUPABASE_KEY},
        timeout=10,
    )
    response.raise_for_status()
    print("Server running and connected to Supabase")