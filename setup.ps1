# PowerShell Script for Advanced Users
# Run this if you prefer PowerShell over batch files

Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "    Goscraper Windows Setup - Moshi Moshi" -ForegroundColor Cyan
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "[WARNING] Not running as administrator. Some features may not work properly." -ForegroundColor Yellow
    Write-Host "Consider right-clicking and selecting 'Run as administrator'" -ForegroundColor Yellow
    Write-Host ""
}

# Check Python installation
try {
    $pythonVersion = python --version 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[SUCCESS] Python found: $pythonVersion" -ForegroundColor Green
    } else {
        throw "Python not found"
    }
} catch {
    Write-Host "[ERROR] Python is not installed or not in PATH!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install Python from: https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "Make sure to check 'Add Python to PATH' during installation" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

# Check pip
try {
    $pipVersion = pip --version 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[SUCCESS] pip found: $pipVersion" -ForegroundColor Green
    } else {
        throw "pip not found"
    }
} catch {
    Write-Host "[ERROR] pip is not available!" -ForegroundColor Red
    Write-Host "Please ensure pip is installed with Python" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "[INFO] Upgrading pip to latest version..." -ForegroundColor Blue
python -m pip install --upgrade pip

Write-Host ""
Write-Host "[INFO] Installing required packages..." -ForegroundColor Blue
Write-Host "This may take a few minutes..." -ForegroundColor Yellow
Write-Host ""

# Install packages
$installResult = pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "[ERROR] Failed to install some packages!" -ForegroundColor Red
    Write-Host "Trying individual package installation..." -ForegroundColor Yellow
    
    # Try installing packages individually
    $packages = Get-Content requirements.txt
    foreach ($package in $packages) {
        if ($package -and -not $package.StartsWith("#")) {
            Write-Host "Installing $package..." -ForegroundColor Blue
            pip install $package
        }
    }
}

Write-Host ""
Write-Host "[SUCCESS] Package installation completed!" -ForegroundColor Green

# Check for Chrome
$chromeFound = $false
$chromePaths = @(
    "C:\Program Files\Google\Chrome\Application\chrome.exe",
    "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
)

foreach ($path in $chromePaths) {
    if (Test-Path $path) {
        Write-Host "[SUCCESS] Google Chrome found at: $path" -ForegroundColor Green
        $chromeFound = $true
        break
    }
}

if (-not $chromeFound) {
    Write-Host "[WARNING] Google Chrome not found in default locations" -ForegroundColor Yellow
    Write-Host "Please install Chrome from: https://www.google.com/chrome/" -ForegroundColor Yellow
}

# Create .env file if it doesn't exist
if (-not (Test-Path ".env")) {
    Write-Host ""
    Write-Host "[INFO] Creating .env configuration file..." -ForegroundColor Blue
    
    $envContent = @"
# Goscraper API Configuration
# Replace 'your_key_here' with your actual API keys

GROQ_API_KEY=your_groq_api_key_here
SERPAPI_KEY=your_serpapi_key_here

# SMTP Configuration (Optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USER=your_email@gmail.com
EMAIL_PASSWORD=your_app_password_here
"@
    
    $envContent | Out-File -FilePath ".env" -Encoding UTF8
    Write-Host "[SUCCESS] .env template created!" -ForegroundColor Green
} else {
    Write-Host "[INFO] .env file already exists." -ForegroundColor Blue
}

Write-Host ""
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "           Setup Complete!" -ForegroundColor Cyan
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Edit the .env file with your API keys" -ForegroundColor White
Write-Host "2. Run 'launch.bat' or 'launch.ps1' to start the application" -ForegroundColor White
Write-Host ""
Write-Host "API Keys needed:" -ForegroundColor Yellow
Write-Host "- Groq API Key: https://console.groq.com/" -ForegroundColor White
Write-Host "- SerpAPI Key: https://serpapi.com/" -ForegroundColor White
Write-Host ""

Read-Host "Press Enter to continue"
