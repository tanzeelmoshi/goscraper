@echo off
title Goscraper Troubleshooting Tool
color 0E

echo.
echo ===============================================
echo    Goscraper Troubleshooting Tool
echo ===============================================
echo.

echo [INFO] Running system diagnostics...
echo.

REM Check Python installation
echo 1. Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo    [FAIL] Python not found or not in PATH
    echo    Solution: Install Python from https://www.python.org/downloads/
    echo    Make sure to check "Add Python to PATH"
) else (
    echo    [OK] Python found
    python --version
)
echo.

REM Check pip
echo 2. Checking pip...
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo    [FAIL] pip not found
    echo    Solution: Reinstall Python with pip included
) else (
    echo    [OK] pip found
)
echo.

REM Check required packages
echo 3. Checking required packages...
python -c "import streamlit" >nul 2>&1
if %errorlevel% neq 0 (
    echo    [FAIL] Streamlit not installed
    echo    Solution: Run setup.bat or 'pip install streamlit'
) else (
    echo    [OK] Streamlit installed
)

python -c "import requests" >nul 2>&1
if %errorlevel% neq 0 (
    echo    [FAIL] Requests not installed
) else (
    echo    [OK] Requests installed
)

python -c "import selenium" >nul 2>&1
if %errorlevel% neq 0 (
    echo    [FAIL] Selenium not installed
) else (
    echo    [OK] Selenium installed
)

python -c "import groq" >nul 2>&1
if %errorlevel% neq 0 (
    echo    [FAIL] Groq not installed
) else (
    echo    [OK] Groq installed
)
echo.

REM Check Chrome
echo 4. Checking Google Chrome...
if exist "C:\Program Files\Google\Chrome\Application\chrome.exe" (
    echo    [OK] Chrome found (64-bit)
) else if exist "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" (
    echo    [OK] Chrome found (32-bit)
) else (
    echo    [FAIL] Chrome not found
    echo    Solution: Install Chrome from https://www.google.com/chrome/
)
echo.

REM Check .env file
echo 5. Checking configuration...
if exist .env (
    echo    [OK] .env file found
    findstr /C:"your_" .env >nul 2>&1
    if %errorlevel% equ 0 (
        echo    [WARNING] .env file contains placeholder values
        echo    Solution: Edit .env file with your actual API keys
    ) else (
        echo    [OK] .env file appears configured
    )
) else (
    echo    [FAIL] .env file not found
    echo    Solution: Run setup.bat to create .env template
)
echo.

REM Check network connectivity
echo 6. Checking network connectivity...
ping -n 1 google.com >nul 2>&1
if %errorlevel% neq 0 (
    echo    [FAIL] No internet connection
    echo    Solution: Check your internet connection
) else (
    echo    [OK] Internet connection available
)
echo.

REM Check port availability
echo 7. Checking port 8501 (Streamlit default)...
netstat -an | find "8501" >nul 2>&1
if %errorlevel% equ 0 (
    echo    [WARNING] Port 8501 may be in use
    echo    Solution: Close other Streamlit applications or restart computer
) else (
    echo    [OK] Port 8501 available
)
echo.

REM System information
echo 8. System Information:
echo    OS: %OS%
echo    Processor: %PROCESSOR_ARCHITECTURE%
echo    User: %USERNAME%
echo    Computer: %COMPUTERNAME%
echo.

echo ===============================================
echo    Troubleshooting Complete
echo ===============================================
echo.
echo Common Solutions:
echo.
echo 1. If Python not found:
echo    - Download from https://www.python.org/downloads/
echo    - Check "Add Python to PATH" during installation
echo    - Restart computer after installation
echo.
echo 2. If packages missing:
echo    - Run setup.bat as administrator
echo    - Or manually: pip install -r requirements.txt
echo.
echo 3. If Chrome issues:
echo    - Update Chrome to latest version
echo    - Clear browser cache and cookies
echo.
echo 4. If API errors:
echo    - Check your API keys in .env file
echo    - Verify API key quotas and limits
echo.
echo 5. If firewall issues:
echo    - Add Python to Windows Firewall exceptions
echo    - Temporarily disable antivirus during setup
echo.
pause
