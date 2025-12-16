@echo off
REM I.S.H.A Environment Setup Script
REM This script helps you set up environment variables for I.S.H.A

echo I.S.H.A Environment Setup
echo =========================
echo.
echo This script will help you set up your Gemini API key securely.
echo.
echo 1. Get your API key from: https://aistudio.google.com/app/apikey
echo 2. Copy your API key
echo 3. When prompted below, paste your API key
echo.
echo Note: This will set a system environment variable.
echo Administrator privileges may be required.
echo.

set /p GEMINI_API_KEY="Enter your Gemini API Key: "

if "%GEMINI_API_KEY%"=="" (
    echo Error: API key cannot be empty.
    pause
    exit /b 1
)

REM Try to set system environment variable (requires admin)
setx GEMINI_API_KEY "%GEMINI_API_KEY%" /M

if %errorlevel% neq 0 (
    echo.
    echo Failed to set system environment variable.
    echo This may require administrator privileges.
    echo.
    echo Alternatively, you can:
    echo 1. Create a .env file in the ISHA_Assistant directory
    echo 2. Add: GEMINI_API_KEY=your_key_here
    echo.
    pause
    exit /b 1
)

echo.
echo Success! Environment variable GEMINI_API_KEY has been set.
echo You can now run I.S.H.A.
echo.
pause