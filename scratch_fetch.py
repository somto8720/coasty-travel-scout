import requests
import os
import sys

# Import our updated function
from travel_agent import generate_flight_recorder

API_KEY = os.environ.get("COASTY_API_KEY", "sk-coasty-live-07f8f0b830e51f74fcfe83966eecabb7c6a29ca958a4f9bc")
BASE = "https://coasty.ai/v1"
HDRS = {"X-API-Key": API_KEY}

run_id = "007e031c-b9ee-477b-af84-7e878cd24ac5"
print(f"Fetching run {run_id}...")

try:
    res = requests.get(f"{BASE}/runs/{run_id}", headers=HDRS, timeout=30)
    res.raise_for_status()
    data = res.json()
    result = data.get("result", "No result returned by agent.")
    
    print(f"\nExtracted Result from Coasty: {result}\n")
    
    # Re-generate the HTML with our new code
    generate_flight_recorder(run_id, result)
except Exception as e:
    print(f"Error: {e}")
