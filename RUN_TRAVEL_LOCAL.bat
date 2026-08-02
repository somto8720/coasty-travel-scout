@echo off
cd /d "%~dp0"
set COASTY_API_KEY=sk-coasty-live-07f8f0b830e51f74fcfe83966eecabb7c6a29ca958a4f9bc
set PYTHONIOENCODING=utf-8

echo ===========================================================
echo   Coasty Travel Deal Scout - Local Execution
echo ============================================================

echo [1/2] Installing dependencies via uv...
uv pip install requests mss pyautogui pillow pyperclip >nul 2>&1
echo Dependencies ready!
echo.
echo [2/2] Launching Local Travel Scout...
echo.
echo  ** WARNING: DO NOT TOUCH YOUR MOUSE OR KEYBOARD! **
echo  ** Coasty will take physical control of your computer to run the workflow. **
echo  ** Move your mouse to any of the 4 corners of the screen to abort the script. **
echo.
echo  TIP: Press Win + Alt + R right now if you want to screen record this!
echo.
pause

uv run --with requests --with mss --with pyautogui --with pillow --with pyperclip --python 3.12 -- python local_travel.py

pause
