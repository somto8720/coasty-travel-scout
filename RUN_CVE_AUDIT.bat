@echo off
color 0A
title Coasty Cybersecurity CVE Auditor

echo ============================================================
echo   Coasty CVE Triage Console - Setup ^& Run
echo ============================================================
echo.
echo [1/2] Checking dependencies...
uv pip install -q requests mss pillow pyautogui pyperclip
echo Dependencies ready!
echo.
echo [2/2] Launching Cybersecurity Triage Agent...
echo.
echo  ** WARNING: DO NOT TOUCH YOUR MOUSE OR KEYBOARD! **
echo  ** Coasty will take physical control of your computer to run the workflow. **
echo  ** Move your mouse to any of the 4 corners of the screen to abort the script. **
echo.
echo  TIP: Press Win + Alt + R right now if you want to screen record this!
echo.
pause

set PYTHONIOENCODING=utf-8
uv run --with requests --with mss --with pillow --with pyautogui --with pyperclip --python 3.12 -- python local_cve_auditor.py

echo.
echo Script finished! Check your folder for cve_audit_replay.gif!
pause
