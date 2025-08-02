@echo off
title Create Desktop Shortcuts - Goscraper

echo.
echo ===============================================
echo    Creating Desktop Shortcuts for Goscraper
echo ===============================================
echo.

set "CURRENT_DIR=%~dp0"
set "DESKTOP=%USERPROFILE%\Desktop"

echo Creating shortcuts on desktop...
echo.

REM Create shortcut for Launch
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\Goscraper - Launch.lnk'); $Shortcut.TargetPath = '%CURRENT_DIR%launch.bat'; $Shortcut.WorkingDirectory = '%CURRENT_DIR%'; $Shortcut.IconLocation = 'shell32.dll,25'; $Shortcut.Description = 'Launch Goscraper Lead Generation Tool'; $Shortcut.Save()"

if %errorlevel% equ 0 (
    echo [SUCCESS] Created "Goscraper - Launch" shortcut
) else (
    echo [ERROR] Failed to create launch shortcut
)

REM Create shortcut for Setup
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\Goscraper - Setup.lnk'); $Shortcut.TargetPath = '%CURRENT_DIR%setup.bat'; $Shortcut.WorkingDirectory = '%CURRENT_DIR%'; $Shortcut.IconLocation = 'shell32.dll,162'; $Shortcut.Description = 'Setup Goscraper Lead Generation Tool'; $Shortcut.Save()"

if %errorlevel% equ 0 (
    echo [SUCCESS] Created "Goscraper - Setup" shortcut
) else (
    echo [ERROR] Failed to create setup shortcut
)

REM Create shortcut for Troubleshoot
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\Goscraper - Troubleshoot.lnk'); $Shortcut.TargetPath = '%CURRENT_DIR%troubleshoot.bat'; $Shortcut.WorkingDirectory = '%CURRENT_DIR%'; $Shortcut.IconLocation = 'shell32.dll,78'; $Shortcut.Description = 'Troubleshoot Goscraper Issues'; $Shortcut.Save()"

if %errorlevel% equ 0 (
    echo [SUCCESS] Created "Goscraper - Troubleshoot" shortcut
) else (
    echo [ERROR] Failed to create troubleshoot shortcut
)

REM Create shortcut for Config folder
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\Goscraper - Config Folder.lnk'); $Shortcut.TargetPath = '%CURRENT_DIR%'; $Shortcut.IconLocation = 'shell32.dll,4'; $Shortcut.Description = 'Open Goscraper Configuration Folder'; $Shortcut.Save()"

if %errorlevel% equ 0 (
    echo [SUCCESS] Created "Goscraper - Config Folder" shortcut
) else (
    echo [ERROR] Failed to create config folder shortcut
)

echo.
echo ===============================================
echo    Desktop Shortcuts Created Successfully!
echo ===============================================
echo.
echo The following shortcuts have been added to your desktop:
echo.
echo 1. "Goscraper - Launch"       - Start the application
echo 2. "Goscraper - Setup"        - Run setup/installation
echo 3. "Goscraper - Troubleshoot" - Diagnose issues
echo 4. "Goscraper - Config Folder" - Open configuration folder
echo.
echo You can now access Goscraper directly from your desktop!
echo.
pause
