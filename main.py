import os
import time
import requests
import sys

# Requirements: pip install requests

API_KEY = os.environ.get("COASTY_API_KEY", "sk-coasty-live-...")
BASE = "https://coasty.ai/v1"
HEADERS = {"X-API-Key": API_KEY, "Content-Type": "application/json"}

def provision_machine():
    print("Provisioning a new Coasty machine...")
    res = requests.post(f"{BASE}/machines", headers=HEADERS, json={"display_name": "trader-machine"}, timeout=30)
    res.raise_for_status()
    machine = res.json()
    print(f"Machine provisioned: {machine['id']}")
    return machine['id']

def create_workflow():
    print("Defining and creating the Stock Trader workflow...")
    definition = {
        "steps": [
            {
                "id": "trade",
                "type": "task",
                "task": "Navigate to tradingview.com. Look up the chart for TSLA. Analyze the candlestick chart. If the stock looks like it's breaking out or trending upwards, click the Paper Trading Buy button to purchase shares. If not, do nothing. Wait for the order to confirm.",
                "save_as": "trade_result",
            }
        ]
    }

    wf = requests.post(
        f"{BASE}/workflows",
        headers=HEADERS,
        json={
            "name": "Autonomous TSLA Trader",
            "slug": "autonomous-tsla-trader",
            "definition": definition,
        },
        timeout=30,
    ).json()
    
    print(f"Workflow Created: {wf['id']} (version {wf['version']})")
    return wf['id']

def run_workflow(wf_id, machine_id):
    print(f"Starting workflow run on machine {machine_id}...")
    run = requests.post(
        f"{BASE}/workflows/{wf_id}/runs",
        headers=HEADERS,
        json={
            "machine_id": machine_id,
            "budget_cents": 200  # $2.00 max budget for safety
        },
        timeout=30,
    ).json()
    
    run_id = run["id"]
    print(f"Run Started! Run ID: {run_id}")
    
    # Poll for completion
    terminal_states = {"succeeded", "failed", "cancelled", "timed_out"}
    status = run["status"]
    
    while status not in terminal_states:
        time.sleep(5)
        run = requests.get(f"{BASE}/runs/{run_id}", headers=HEADERS, timeout=30).json()
        status = run["status"]
        steps = run.get("steps_completed", 0)
        print(f"Status: {status} | Steps Completed: {steps}")
        
    print("\nWorkflow Execution Finished!")
    print(f"Final Status: {run['status']}")
    if "result" in run:
        print(f"Result: {run['result']}")

if __name__ == "__main__":
    try:
        machine_id = provision_machine()
        wf_id = create_workflow()
        run_workflow(wf_id, machine_id)
    except Exception as e:
        print(f"An error occurred: {e}")
