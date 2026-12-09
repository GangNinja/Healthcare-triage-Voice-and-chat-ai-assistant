@echo off
echo Starting Medical Voice Triage Assistant...
echo.
echo Make sure you have ngrok running if you want to receive phone calls!
echo.

REM Activate virtual environment and run the application
call .veenv\Scripts\activate.bat
python main.py

pause