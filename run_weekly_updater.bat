@echo off
chcp 65001 > nul
setlocal

cd /d "%~dp0"

echo ======================================================================
echo [YouTube English Script] Weekly Auto-Updater
echo ======================================================================
echo Starting weekly update pipeline at %date% %time%...
echo.

python run_weekly_update.py 7

if %ERRORLEVEL% equ 0 (
    echo.
    echo ======================================================================
    echo [SUCCESS] Weekly update completed successfully!
    echo Check the generated .docx files in the current directory.
    echo ======================================================================
) else (
    echo.
    echo ======================================================================
    echo [ERROR] An error occurred during the update process.
    echo Please check weekly_updater.log for details.
    echo ======================================================================
    pause
)

timeout /t 5 > nul
