@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 (
    py -3.11 scripts\cli.py preview
) else (
    python scripts\cli.py preview
)
if errorlevel 1 (
    echo The task stopped. See the error above and INSTRUCTIONS.md.
    pause
    exit /b 1
)
echo Done. Open the output folder.
pause
