@echo off
echo ============================================================
echo   Coasty Autonomous Stock Trader v2 - Setup ^& Run
echo ============================================================
echo.

REM Set your Coasty API key here
set COASTY_API_KEY=sk-coasty-live-07f8f0b830e51f74fcfe83966eecabb7c6a29ca958a4f9bc

REM Add uv to PATH
set PATH=%USERPROFILE%\.local\bin;%PATH%

echo [1/2] Installing dependencies via uv...
uv run --with requests --with mss --with pyautogui --with pillow --with pyperclip --python 3.12 -- python -c "print('Dependencies ready!')"
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Dependency install failed.
    pause
    exit /b 1
)

echo.
echo [2/2] Starting the Autonomous Stock Trader v2...
echo.
echo  ** Chrome will open to TradingView automatically **
echo  ** Your mouse WILL move on its own! **
echo  ** Move mouse to any screen corner to abort instantly **
echo.
pause

uv run --with requests --with mss --with pyautogui --with pillow --with pyperclip --python 3.12 -- python local_trader.py

echo.
pause
