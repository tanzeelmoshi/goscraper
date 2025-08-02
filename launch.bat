@echo off
title Goscraper - Moshi Moshi Lead Generation Tool
color 0B

echo.
echo ===============================================
echo    Goscraper - Moshi Moshi Lead Generation
echo ===============================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found! Please run setup.bat first.
    echo.
    pause
    exit /b 1
)

REM Check if required packages are installed
echo [INFO] Checking dependencies...
python -c "import streamlit" >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Streamlit not installed! Please run setup.bat first.
    echo.
    pause
    exit /b 1
)

REM Check if .env file exists
if not exist .env (
    echo [WARNING] .env file not found!
    echo Please create .env file with your API keys or run setup.bat
    echo.
)

echo [INFO] Starting Goscraper...
echo.
echo The application will open in your default web browser.
echo Use Ctrl+C to stop the application.
echo.

REM Launch Streamlit
streamlit run google.py --server.port 8501 --server.headless true

echo.
echo Application stopped.
pause
