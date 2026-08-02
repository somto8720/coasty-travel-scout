@echo off
cd /d "%~dp0"
echo ============================================================
echo   Coasty Burner Agent ^& Flight Recorder - Setup ^& Run
echo ============================================================
echo.

REM Set your Coasty API key here
set COASTY_API_KEY=sk-coasty-live-07f8f0b830e51f74fcfe83966eecabb7c6a29ca958a4f9bc

REM Add uv to PATH
set PATH=%USERPROFILE%\.local\bin;%PATH%

echo [1/2] Installing dependencies via uv...
uv run --with requests --python 3.12 -- python -c "print('Dependencies ready!')"
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Dependency install failed.
    pause
    exit /b 1
)

echo.
echo [2/2] Deploying Coasty Cloud Agent...
echo.
echo  ** Your mouse will NOT move! **
echo  ** Coasty is provisioning a cloud VM and doing the work remotely. **
echo  ** You can continue using your computer normally while this runs. **
echo.
pause

uv run --with requests --python 3.12 -- python burner_agent.py

echo.
pause
