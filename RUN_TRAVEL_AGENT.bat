@echo off
cd /d "%~dp0"
set COASTY_API_KEY=sk-coasty-live-07f8f0b830e51f74fcfe83966eecabb7c6a29ca958a4f9bc
set PYTHONIOENCODING=utf-8

echo ===========================================================
echo   Coasty Travel Deal Scout - Setup ^& Run
echo ============================================================

echo [1/2] Installing dependencies via uv...
uv pip install requests >nul 2>&1
echo Dependencies ready!
echo.
echo [2/2] Deploying Coasty Cloud Agent...
echo.
echo  ** Your mouse will NOT move! **
echo  ** Coasty is provisioning a cloud VM and doing the work remotely. **
echo  ** You can continue using your computer normally while this runs. **
echo.
pause
uv run --with requests --with pillow --python 3.12 -- python travel_agent.py
pause
