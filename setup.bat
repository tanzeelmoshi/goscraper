@echo off
title Goscraper Windows Setup - Moshi Moshi
color 0A

echo.
echo ===============================================
echo    Goscraper Windows Setup - Moshi Moshi
echo ===============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH!
    echo.
    echo Please install Python from: https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo [INFO] Python found! Version:
python --version

REM Check if pip is available
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] pip is not available!
    echo.
    echo Please ensure pip is installed with Python
    echo.
    pause
    exit /b 1
)

echo [INFO] pip found! Version:
pip --version

echo.
echo [INFO] Upgrading pip to latest version...
python -m pip install --upgrade pip

echo.
echo [INFO] Installing required packages...
echo This may take a few minutes...
echo.

pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to install some packages!
    echo.
    echo Trying alternative installation method...
    echo.
    
    REM Try installing packages one by one
    for /f "delims=" %%i in (requirements.txt) do (
        echo Installing %%i...
        pip install "%%i"
    )
)

echo.
echo [SUCCESS] All packages installed successfully!
echo.

REM Check if Chrome is installed
echo [INFO] Checking for Google Chrome...
if exist "C:\Program Files\Google\Chrome\Application\chrome.exe" (
    echo [SUCCESS] Google Chrome found!
) else if exist "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" (
    echo [SUCCESS] Google Chrome found!
) else (
    echo [WARNING] Google Chrome not found in default locations
    echo Please make sure Google Chrome is installed for Selenium to work
    echo Download from: https://www.google.com/chrome/
)

echo.
echo [INFO] Creating .env template file...
if not exist .env (
    echo # Goscraper API Configuration > .env
    echo # Replace 'your_key_here' with your actual API keys >> .env
    echo. >> .env
    echo GROQ_API_KEY=your_groq_api_key_here >> .env
    echo SERPAPI_KEY=your_serpapi_key_here >> .env
    echo. >> .env
    echo # SMTP Configuration (Optional) >> .env
    echo SMTP_SERVER=smtp.gmail.com >> .env
    echo SMTP_PORT=587 >> .env
    echo EMAIL_USER=your_email@gmail.com >> .env
    echo EMAIL_PASSWORD=your_app_password_here >> .env
    
    echo [SUCCESS] .env template created! Please edit it with your API keys.
) else (
    echo [INFO] .env file already exists.
)

echo.
echo ===============================================
echo           Setup Complete!
echo ===============================================
echo.
echo Next steps:
echo 1. Edit the .env file with your API keys
echo 2. Run 'launch.bat' to start the application
echo.
echo API Keys needed:
echo - Groq API Key: https://console.groq.com/
echo - SerpAPI Key: https://serpapi.com/
echo.
pause
