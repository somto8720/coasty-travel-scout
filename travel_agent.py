"""
=============================================================
  Coasty Burner Agent & Flight Recorder
  Built for the Coasty Contest: https://coasty.ai/docs
=============================================================

This script uses the Coasty /v1/tasks "Fire and Forget" API.
It deploys a cloud agent to autonomously create a GitHub account 
using a temporary email service, handling the email verification loop.

Then, it downloads the exact pixels the model saw and generates
an HTML Flight Recorder report to visualize the agent's thought process.

Requirements:
  pip install requests
"""

import os
import sys
import time
import json
import webbrowser
import requests
import base64
from io import BytesIO

# ─────────────────────────────────────────────────────────────
# 1. CONFIG
# ─────────────────────────────────────────────────────────────
API_KEY = os.environ.get("COASTY_API_KEY")
if not API_KEY:
    print("=" * 60)
    print("ERROR: COASTY_API_KEY environment variable is required.")
    print("=" * 60)
    sys.exit(1)

BASE = "https://coasty.ai/v1"
HDRS = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json",
}

# The insane prompt that proves Coasty can handle complex UI and data extraction
TASK_PROMPT = """
Go to Google Flights (https://www.google.com/flights).
First, click the origin city input box, type "JFK", and PRESS ENTER or click the autocomplete dropdown to lock it in.
Next, click the destination city input box, type "LHR", and PRESS ENTER or click the autocomplete dropdown to lock it in.
Click the departure date box. Use the calendar picker to select a Friday about one month from today, then click the Sunday of that same weekend for the return date, and click 'Done'.
Click the Search button (often a magnifying glass or blue button).
Once the results load, ensure they are sorted by "Best" or "Cheapest".
Extract the flight times, airline, and total price of the absolute cheapest flight option visible on the page.
Write this final best flight information into a scratchpad or just leave it on the screen.
Your final goal is to have the absolute cheapest flight clearly selected or visible.
"""

# ─────────────────────────────────────────────────────────────
# 2. RUN THE CLOUD TASK
# ─────────────────────────────────────────────────────────────
def run_cloud_task():
    print("\n🚀 DEPLOYING CLOUD AGENT...")
    print("Task: Navigate Google Flights and find the cheapest weekend trip from NYC to London.")
    
    while True:
        try:
            res = requests.post(
                f"{BASE}/tasks",
                headers=HDRS,
                json={
                    "task": TASK_PROMPT,
                    "max_steps": 100,
                    "deadline_seconds": 1200
                },
                timeout=30
            )
            if res.ok:
                run_id = res.json()["id"]
                print(f"\n✅ Agent deployed! Run ID: {run_id}")
                break
            else:
                print(f"Failed to submit task: {res.text}")
                sys.exit(1)
        except requests.RequestException as e:
            print(f"Network error deploying agent: {e}")
            print("Retrying deploy in 15 seconds...")
            time.sleep(15)
            
    print("The agent is now working autonomously in the cloud.")
    print("You can use your computer normally. Waiting for completion...\n")
    
    # Poll for completion
    while True:
        try:
            status_res = requests.get(f"{BASE}/runs/{run_id}", headers=HDRS, timeout=30)
            status_res.raise_for_status()
            data = status_res.json()
            
            status = data.get("status")
            print(f"[{time.strftime('%X')}] Status: {status}...")
            
            if status == "failed":
                # Check if it was a capacity error
                err = data.get("error", {})
                if err.get("code") == "PROVIDER_CAPACITY_EXCEEDED":
                    print(f"\n⚠️ Coasty servers are full right now (Capacity Exceeded).")
                    print("Auto-retrying in 15 seconds so you don't have to...")
                    time.sleep(15)
                    return run_cloud_task()
                else:
                    print(f"\n❌ Task finished with status: FAILED!")
                    return run_id, data.get("result", "No result returned.")
                    
            if status in ["succeeded", "cancelled", "timed_out"]:
                print(f"\n🎉 Task finished with status: {status.upper()}!")
                return run_id, data.get("result", "No result returned.")
                
        except requests.RequestException as e:
            print(f"Polling error: {e}")
            
        time.sleep(10)

# ─────────────────────────────────────────────────────────────
# 3. GENERATE FLIGHT RECORDER
# ─────────────────────────────────────────────────────────────
def generate_flight_recorder(run_id, final_result):
    print("\n📥 Downloading frame-by-frame telemetry... (This involves large image files and can take 30-60 seconds, please don't close!)")
    
    res = requests.get(
        f"{BASE}/runs/{run_id}/screenshots?include_image=true",
        headers=HDRS,
        timeout=120
    )
    res.raise_for_status()
    frames = res.json().get("data", [])
    
    if not isinstance(frames, list):
        print(f"Warning: Unexpected API response format: {frames}")
        frames = []
    
    if not frames:
        print("No screenshots found for this run.")
        return
        
    print(f"Downloaded {len(frames)} frames. Generating HTML report...")
    
    # Generate the animated GIF for Twitter!
    try:
        print("\n🎬 Generating animated replay GIF for X/Twitter...")
        from PIL import Image
        images = []
        for frame in frames:
            b64_image = frame.get("image_b64", frame.get("screenshot", ""))
            if b64_image:
                img_data = base64.b64decode(b64_image)
                img = Image.open(BytesIO(img_data)).convert("RGB")
                images.append(img)
                
        if images:
            gif_path = os.path.abspath("travel_replay.gif")
            images[0].save(
                gif_path,
                save_all=True,
                append_images=images[1:],
                duration=1500, # 1.5 seconds per frame
                loop=0,
                optimize=True
            )
            print(f"✅ GIF generated successfully: {gif_path}")
            print("You can post this directly to X!")
    except Exception as e:
        print(f"Failed to generate GIF: {e}")
        
    # Generate HTML report
    
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Coasty Flight Recorder - {run_id}</title>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 40px 20px; }}
            .container {{ max-width: 1400px; margin: 0 auto; }}
            h1 {{ text-align: center; color: #38bdf8; font-size: 2.5rem; margin-bottom: 10px; }}
            p.subtitle {{ text-align: center; color: #94a3b8; font-size: 1.1rem; margin-bottom: 40px; }}
            
            .timeline {{ display: flex; flex-direction: column; gap: 40px; }}
            .frame-card {{ background: #1e293b; border-radius: 12px; overflow: hidden; box-shadow: 0 10px 15px -3px rgba(0,0,0,0.5); border: 1px solid #334155; display: flex; flex-direction: column; }}
            
            .card-header {{ padding: 20px; border-bottom: 1px solid #334155; display: flex; justify-content: space-between; align-items: center; background: #0f172a; }}
            .step-badge {{ background: #38bdf8; color: #0f172a; padding: 5px 12px; border-radius: 20px; font-weight: bold; font-size: 0.9rem; }}
            .degraded-badge {{ background: #ef4444; color: white; padding: 5px 12px; border-radius: 20px; font-weight: bold; font-size: 0.9rem; margin-left: 10px; }}
            
            .reasoning {{ font-size: 1.1rem; line-height: 1.5; color: #e2e8f0; font-style: italic; }}
            
            .card-body {{ display: flex; gap: 20px; padding: 20px; }}
            .image-container {{ flex: 2; border: 1px solid #475569; border-radius: 8px; overflow: hidden; background: #000; }}
            .image-container img {{ width: 100%; height: auto; display: block; }}
            
            .actions-container {{ flex: 1; background: #0f172a; padding: 15px; border-radius: 8px; border: 1px solid #334155; font-family: monospace; font-size: 0.9rem; overflow-y: auto; max-height: 500px; }}
            .action-item {{ margin-bottom: 15px; padding-bottom: 15px; border-bottom: 1px dashed #334155; }}
            .action-item:last-child {{ border-bottom: none; margin-bottom: 0; padding-bottom: 0; }}
            .action-type {{ color: #a78bfa; font-weight: bold; margin-bottom: 5px; }}
            .action-params {{ color: #cbd5e1; white-space: pre-wrap; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Coasty AI: Flight Recorder</h1>
            <p class="subtitle">Mission: Autonomous Travel Scout (Google Flights Data Extraction)</p>
            
            <div style="background: #1e293b; border: 2px solid #38bdf8; border-radius: 12px; padding: 25px; margin-bottom: 40px; box-shadow: 0 4px 15px rgba(56, 189, 248, 0.2);">
                <h2 style="color: #38bdf8; margin-top: 0; margin-bottom: 15px;">Final Extracted Data</h2>
                <div style="font-size: 1.2rem; line-height: 1.6; color: #f8fafc; white-space: pre-wrap;">
                    {final_result.get('summary', str(final_result)) if isinstance(final_result, dict) else str(final_result)}
                </div>
            </div>
            
            <div class="timeline">
    """
    
    for i, frame in enumerate(frames):
                
        b64_image = frame.get("image_b64", frame.get("screenshot", ""))
        metadata = frame.get("metadata", {})
        
        reasoning = metadata.get("reasoning", "No reasoning provided.")
        actions = metadata.get("actions", [])
        is_degraded = frame.get("degraded", False)
        
        degraded_html = '<span class="degraded-badge">⚠️ STALE FRAME (DEGRADED)</span>' if is_degraded else ''
        
        actions_html = ""
        for act in actions:
            atype = act.get("action_type", "unknown")
            params = json.dumps(act.get("params", {}), indent=2)
            actions_html += f"""
                <div class="action-item">
                    <div class="action-type">⚡ {atype}</div>
                    <div class="action-params">{params}</div>
                </div>
            """
            
        html += f"""
                <div class="frame-card">
                    <div class="card-header">
                        <div style="display: flex; align-items: center;">
                            <span class="step-badge">Step {i+1}</span>
                            {degraded_html}
                        </div>
                        <div class="reasoning">"{reasoning}"</div>
                    </div>
                    <div class="card-body">
                        <div class="image-container">
                            <img src="data:image/png;base64,{b64_image}" alt="Screenshot {i+1}">
                        </div>
                        <div class="actions-container">
                            <h3 style="color: #94a3b8; margin-top: 0; border-bottom: 1px solid #334155; padding-bottom: 10px;">Actions Executed</h3>
                            {actions_html}
                        </div>
                    </div>
                </div>
        """
        
    html += """
            </div>
        </div>
    </body>
    </html>
    """
    
    report_path = os.path.abspath("travel_recorder.html")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html)
        
    print(f"\n✅ Travel Recorder generated: {report_path}")
    print("Opening in your browser now...")
    webbrowser.open(f"file://{report_path}")

# ─────────────────────────────────────────────────────────────
# 4. ENTRY POINT
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    run_id, final_result = run_cloud_task()
    generate_flight_recorder(run_id, final_result)
