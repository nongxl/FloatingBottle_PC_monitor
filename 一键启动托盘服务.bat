@echo off
echo ==============================================
echo   FloatingBottle PC Monitor Startup
echo ==============================================
echo.
echo Checking and installing Python dependencies...
python -m pip install -r requirements.txt

echo.
echo Starting FloatingBottle tray service in background...
start "" pythonw pc_monitor.pyw

echo.
echo Startup command sent!
echo Please check the system tray (bottom right corner) for the blue water drop icon.
echo This window will close in 3 seconds...
timeout /t 3 >nul
