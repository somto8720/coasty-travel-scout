@echo off
cd /d "%~dp0"
set COASTY_API_KEY=sk-coasty-live-07f8f0b830e51f74fcfe83966eecabb7c6a29ca958a4f9bc
set PYTHONIOENCODING=utf-8

echo ===========================================================
echo   Coasty Local Burner Agent - Setup ^& Run
echo ============================================================

echo [1/2] Installing dependencies via uv...
uv pip install requests mss pyautogui pillow pyperclip >nul 2>&1
echo Dependencies ready!
echo.
echo [2/2] Deploying Coasty Local Agent...
echo.
echo  ** DO NOT MOVE YOUR MOUSE ONCE IT STARTS! **
echo  ** Coasty is taking control of your physical mouse. **
echo  ** Drag your mouse to any corner of the screen to abort. **
echo.
pause

uv run --with requests --with mss --with pyautogui --with pillow --with pyperclip --python 3.12 -- python local_burner.py

pause
