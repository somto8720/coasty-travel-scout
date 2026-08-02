"""
=============================================================
  Coasty Autonomous Stock Trader — Local Screen Agent v3
  Built for the Coasty Contest: https://coasty.ai/docs
=============================================================

FIXES in v3:
  - Uses Windows API to FORCE Chrome to front before every turn
  - Minimizes the CMD window so it never steals focus
  - Adds popup dismissal as first goal
  - Uses Ctrl+K for TradingView search (more reliable than '/')
"""

import os
import sys
import time
import uuid
import json
import base64
import random
import subprocess
import ctypes
from ctypes import wintypes

import requests
import pyautogui
import mss
from PIL import Image
from io import BytesIO

# ─────────────────────────────────────────────────────────────
# 1. SAFETY & CONFIG
# ─────────────────────────────────────────────────────────────
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.3

MAX_TURNS_PER_GOAL = 15
RETRY_CAP = 4
RETRY_BUDGET_SECONDS = 120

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


# ─────────────────────────────────────────────────────────────
# 2. WINDOWS FOCUS MANAGEMENT
# ─────────────────────────────────────────────────────────────
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)


def minimize_self():
    """Minimize the CMD/console window running this script."""
    try:
        hwnd = kernel32.GetConsoleWindow()
        if hwnd:
            user32.ShowWindow(hwnd, 6)  # SW_MINIMIZE
            print("[init] Console window minimized.")
    except Exception as e:
        print(f"[init] Could not minimize console: {e}")


def bring_chrome_to_front():
    """Find Chrome window and force it to the foreground."""
    chrome_hwnd = None

    def callback(hwnd, lParam):
        nonlocal chrome_hwnd
        if user32.IsWindowVisible(hwnd):
            length = user32.GetWindowTextLengthW(hwnd)
            if length > 0:
                buff = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buff, length + 1)
                title = buff.value.lower()
                if "tradingview" in title or "google chrome" in title or "chrome" in title:
                    chrome_hwnd = hwnd
                    return False  # found it, stop
        return True

    user32.EnumWindows(EnumWindowsProc(callback), 0)

    if chrome_hwnd:
        # Restore if minimized, then bring to front
        user32.ShowWindow(chrome_hwnd, 9)   # SW_RESTORE
        user32.SetForegroundWindow(chrome_hwnd)
        time.sleep(0.4)
        return True
    else:
        # Fallback: Alt+Tab
        pyautogui.hotkey("alt", "tab")
        time.sleep(0.5)
        return False


# ─────────────────────────────────────────────────────────────
# 3. SCREEN CAPTURE
# ─────────────────────────────────────────────────────────────
def capture_screen():
    """Capture primary monitor. Always brings Chrome to front first."""
    bring_chrome_to_front()
    time.sleep(0.3)

    with mss.mss() as sct:
        monitor = sct.monitors[1]
        raw = sct.grab(monitor)
        img = Image.frombytes("RGB", raw.size, raw.bgra, "raw", "BGRX")

        orig_w, orig_h = img.size
        send_w, send_h = 1280, 720
        img_resized = img.resize((send_w, send_h), Image.LANCZOS)

        buf = BytesIO()
        img_resized.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

        scale_x = orig_w / send_w
        scale_y = orig_h / send_h
        return b64, send_w, send_h, scale_x, scale_y


# ─────────────────────────────────────────────────────────────
# 4. SESSION MANAGEMENT
# ─────────────────────────────────────────────────────────────
def create_session(width, height):
    """Create a Coasty session with safety policy."""
    payload = {
        "cua_version": "v5",
        "screen_width": width,
        "screen_height": height,
        "action_policy": {
            "allowed_actions": [
                "click", "move", "type_text", "key_press",
                "key_combo", "scroll", "drag", "wait",
            ],
            "blocked_keys": ["escape"],
            "block_window_close": True,
            "max_actions": 5,
        },
        "instructions": (
            "Be precise. Before clicking, confirm the target element is "
            "actually visible in the CURRENT screenshot. Click the visual "
            "center of elements. If an element is not visible, scroll. "
            "The Chrome browser window is ALWAYS in focus — do NOT try to "
            "click the taskbar or switch windows. Just interact with what "
            "you see on screen."
        ),
    }

    key = f"session-create-{uuid.uuid4().hex}"
    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    resp = requests.post(
        f"{BASE}/sessions",
        headers={**HDRS, "Idempotency-Key": key},
        data=body,
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()["session_id"]


def delete_session(session_id):
    """Clean up the session."""
    try:
        resp = requests.delete(f"{BASE}/sessions/{session_id}", headers=HDRS, timeout=15)
        print(f"[cleanup] Session {'deleted' if resp.ok else f'status {resp.status_code}'}.")
    except Exception as e:
        print(f"[cleanup] Delete failed: {e}")


# ─────────────────────────────────────────────────────────────
# 5. PREDICT WITH RETRY
# ─────────────────────────────────────────────────────────────
def predict(session_id, screenshot_b64, instruction):
    """Send screenshot + micro-goal to Coasty."""
    payload = {
        "screenshot": screenshot_b64,
        "instruction": instruction,
    }
    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    request_key = f"step-{uuid.uuid4().hex}"

    first_fail = None
    for attempt in range(RETRY_CAP):
        try:
            resp = requests.post(
                f"{BASE}/sessions/{session_id}/predict",
                headers={**HDRS, "Idempotency-Key": request_key},
                data=body,
                timeout=30,
            )
        except requests.RequestException as e:
            print(f"  [!] Transport error (attempt {attempt+1}): {e}")
            first_fail = first_fail or time.monotonic()
            time.sleep(random.uniform(1, min(30, 2 ** attempt)))
            continue

        if resp.ok:
            return resp.json()

        try:
            error = resp.json().get("error", {})
        except (ValueError, AttributeError):
            error = {}

        if error.get("retryable") and error.get("retry_with_same_idempotency_key"):
            first_fail = first_fail or time.monotonic()
            if (time.monotonic() - first_fail) > RETRY_BUDGET_SECONDS:
                resp.raise_for_status()
            retry_after = int(resp.headers.get("Retry-After", 2))
            time.sleep(max(retry_after, random.uniform(1, min(30, 2 ** attempt))))
            continue

        resp.raise_for_status()

    raise RuntimeError("Predict failed after max retries")


# ─────────────────────────────────────────────────────────────
# 6. LOCAL ACTION EXECUTOR
# ─────────────────────────────────────────────────────────────
def execute_action(action, scale_x, scale_y):
    """Execute a structured Coasty action using pyautogui."""
    atype = action.get("action_type")
    params = action.get("params", {})

    try:
        if atype == "click":
            x = int(params["x"] * scale_x)
            y = int(params["y"] * scale_y)
            button = params.get("button", "left")
            clicks = params.get("clicks", 1)
            hold_keys = params.get("hold_keys", [])
            for k in hold_keys:
                pyautogui.keyDown(k)
            pyautogui.click(x=x, y=y, clicks=clicks, button=button)
            for k in reversed(hold_keys):
                pyautogui.keyUp(k)

        elif atype == "move":
            pyautogui.moveTo(int(params["x"] * scale_x), int(params["y"] * scale_y))

        elif atype == "type_text":
            text = params.get("text", "")
            try:
                import pyperclip
                pyperclip.copy(text)
                pyautogui.hotkey("ctrl", "v")
            except ImportError:
                pyautogui.write(text, interval=0.04)

        elif atype == "key_press":
            keys = params.get("keys", [])
            if isinstance(keys, str):
                keys = [keys]
            for k in keys:
                pyautogui.press(k)

        elif atype == "key_combo":
            keys = params.get("keys", [])
            if isinstance(keys, str):
                keys = [keys]
            normalized = ["win" if k in ("cmd", "command") else k for k in keys]
            pyautogui.hotkey(*normalized)

        elif atype == "scroll":
            clicks = params.get("clicks", -3)
            x = int(params["x"] * scale_x) if "x" in params else None
            y = int(params["y"] * scale_y) if "y" in params else None
            if x is not None and y is not None:
                pyautogui.moveTo(x, y)
            direction = params.get("direction", "vertical")
            if direction == "horizontal":
                pyautogui.hscroll(clicks)
            else:
                pyautogui.scroll(clicks)

        elif atype == "drag":
            x1, y1 = int(params["x1"] * scale_x), int(params["y1"] * scale_y)
            x2, y2 = int(params["x2"] * scale_x), int(params["y2"] * scale_y)
            pyautogui.moveTo(x1, y1)
            pyautogui.drag(x2 - x1, y2 - y1, button=params.get("button", "left"), duration=0.5)

        elif atype == "wait":
            time.sleep(params.get("seconds", 1))

        elif atype == "done":
            return "done"
        elif atype == "fail":
            return "fail"
        else:
            print(f"  [?] Unknown action: {atype}, skipping")
            return "skip"

        return "ok"

    except pyautogui.FailSafeException:
        print("\n  FAILSAFE TRIGGERED — Aborting!")
        sys.exit(1)


# ─────────────────────────────────────────────────────────────
# 7. MICRO-GOAL RUNNER
# ─────────────────────────────────────────────────────────────
def run_micro_goal(session_id, goal, goal_num, total_goals):
    """Run a single micro-goal to completion."""
    print(f"\n{'='*60}")
    print(f"  GOAL {goal_num}/{total_goals}: {goal[:70]}")
    print(f"{'='*60}")

    fail_count = 0

    for turn in range(MAX_TURNS_PER_GOAL):
        # Always bring Chrome to front before capturing
        b64, _, _, scale_x, scale_y = capture_screen()

        print(f"\n  --- Turn {turn+1}/{MAX_TURNS_PER_GOAL} ---")

        result = predict(session_id, b64, goal)
        status = result.get("status", "continue")
        actions = result.get("actions", [])
        reasoning = result.get("reasoning", "")

        print(f"  Status: {status} | Actions: {len(actions)}")
        if reasoning:
            print(f"  AI: {reasoning[:150]}")

        if status == "fail":
            fail_count += 1
            if fail_count >= 3:
                print("  [!] Goal failed 3 times. Moving on.")
                return False
            print(f"  [!] Fail (attempt {fail_count}/3). Retrying...")
            time.sleep(1)
            continue

        fail_count = 0

        for i, action in enumerate(actions):
            atype = action.get("action_type", "?")
            params = action.get("params", {})
            param_str = json.dumps(params)
            if len(param_str) > 80:
                param_str = param_str[:80] + "..."
            print(f"    [{i+1}/{len(actions)}] {atype}: {param_str}")

            result_code = execute_action(action, scale_x, scale_y)

            if result_code == "done":
                print(f"    -> DONE!")
                return True
            elif result_code == "fail":
                fail_count += 1
                break
            elif result_code == "skip":
                continue

            time.sleep(0.4)

        if status == "done":
            print("  -> Goal completed!")
            return True

        time.sleep(0.5)

    print(f"  [!] Goal did not complete in {MAX_TURNS_PER_GOAL} turns.")
    return False


# ─────────────────────────────────────────────────────────────
# 8. MAIN
# ─────────────────────────────────────────────────────────────
def main():
    print()
    print("=" * 60)
    print("  COASTY AUTONOMOUS STOCK TRADER v3")
    print("  Move mouse to any corner to abort at any time.")
    print("=" * 60)
    print()

    # ── Open Chrome maximized to TradingView ──
    print("[init] Opening Chrome to TradingView...")
    subprocess.Popen(
        ["start", "chrome", "--start-maximized", "https://www.tradingview.com/chart/"],
        shell=True,
    )
    print("[init] Waiting 12 seconds for TradingView to fully load...")
    time.sleep(12)

    # ── Minimize this CMD window ──
    minimize_self()
    time.sleep(1)

    # ── Force Chrome to front ──
    bring_chrome_to_front()
    time.sleep(0.5)

    # ── Capture & create session ──
    b64, send_w, send_h, scale_x, scale_y = capture_screen()
    print(f"[init] Screen: {send_w}x{send_h}")

    session_id = create_session(send_w, send_h)
    print(f"[init] Session: {session_id}")
    print()

    # ── Micro-goals ──
    goals = [
        # Goal 0: Dismiss any popups
        (
            "The Chrome browser is showing TradingView. "
            "If there are ANY popups, overlays, dialogs, cookie banners, "
            "sign-in prompts, or 'Got it' buttons visible, click to dismiss "
            "or close ALL of them. Click X buttons, 'Got it', 'Close', 'No thanks', "
            "or click outside the popup to dismiss it. "
            "Do NOT click the taskbar or try to switch windows. "
            "[done] when the chart is fully visible with no popups blocking it."
        ),
        # Goal 1: Search TSLA
        (
            "TradingView is showing a stock chart in Chrome. "
            "I need to search for TSLA. Click on the stock symbol/ticker name "
            "shown at the top-left of the chart area to open the symbol search dialog. "
            "When the search dialog opens, select all text in the search field "
            "with Ctrl+A, then type 'TSLA'. "
            "Click on the 'TSLA' (Tesla) result from the dropdown list. "
            "Do NOT click the taskbar. Do NOT try to switch windows. "
            "[done] when the chart title shows TSLA or Tesla."
        ),
        # Goal 2: Switch to NVDA
        (
            "The TSLA chart is visible on TradingView. "
            "Now click on the stock symbol/ticker name at the top-left of the chart "
            "to open symbol search again. Select all with Ctrl+A, type 'NVDA'. "
            "Click the 'NVDA' (NVIDIA) result. "
            "Do NOT click the taskbar. "
            "[done] when the chart title shows NVDA or NVIDIA."
        ),
        # Goal 3: Paper trade
        (
            "The NVDA chart is visible. I want to place a paper trade. "
            "Look for a 'Trading Panel' or 'Paper Trading' button at the very "
            "bottom of the TradingView page. Click it to open the trading panel. "
            "If a Buy button appears, click it. Set quantity to 5 if possible. "
            "Click submit/confirm/place order. "
            "Do NOT click the taskbar. "
            "[done] when an order confirmation appears or the order is in the panel."
        ),
    ]

    results = []

    try:
        for i, goal in enumerate(goals, 1):
            success = run_micro_goal(session_id, goal, i, len(goals))
            results.append((i, success))
            if not success and i < len(goals):
                print(f"\n  Goal {i} incomplete, continuing...")
                time.sleep(1)

    except KeyboardInterrupt:
        print("\n  Interrupted!")
    except Exception as e:
        print(f"\n  Error: {e}")
    finally:
        delete_session(session_id)

    # ── Restore console to show results ──
    try:
        hwnd = kernel32.GetConsoleWindow()
        if hwnd:
            user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    except Exception:
        pass

    print()
    print("=" * 60)
    print("  RESULTS")
    print("=" * 60)
    for num, success in results:
        print(f"  Goal {num}: {'OK' if success else 'INCOMPLETE'}")

    if all(s for _, s in results):
        print("\n  TRADE EXECUTED! Post this to X with @coastyai!")
    else:
        print("\n  Some goals incomplete — but the automation still ran!")
        print("  The screen recording still shows impressive AI control.")
    print("=" * 60)


if __name__ == "__main__":
    main()
