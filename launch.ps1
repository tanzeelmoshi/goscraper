# PowerShell Launch Script
# Alternative to launch.bat for PowerShell users

Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "    Goscraper - Moshi Moshi Lead Generation" -ForegroundColor Cyan
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
try {
    $pythonVersion = python --version 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[SUCCESS] Python found: $pythonVersion" -ForegroundColor Green
    } else {
        throw "Python not found"
    }
} catch {
    Write-Host "[ERROR] Python not found! Please run setup.ps1 first." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check Streamlit
try {
    python -c "import streamlit" 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[SUCCESS] Streamlit is installed" -ForegroundColor Green
    } else {
        throw "Streamlit not found"
    }
} catch {
    Write-Host "[ERROR] Streamlit not installed! Please run setup.ps1 first." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check .env file
if (-not (Test-Path ".env")) {
    Write-Host "[WARNING] .env file not found!" -ForegroundColor Yellow
    Write-Host "Please create .env file with your API keys or run setup.ps1" -ForegroundColor Yellow
    Write-Host ""
}

Write-Host "[INFO] Starting Goscraper..." -ForegroundColor Blue
Write-Host ""
Write-Host "The application will open in your default web browser." -ForegroundColor Green
Write-Host "Use Ctrl+C to stop the application." -ForegroundColor Yellow
Write-Host ""

# Launch Streamlit
try {
    streamlit run google.py --server.port 8501 --server.headless true
} catch {
    Write-Host ""
    Write-Host "[ERROR] Failed to start the application!" -ForegroundColor Red
    Write-Host "Error: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "Application stopped." -ForegroundColor Yellow
Read-Host "Press Enter to exit"
