@echo off
setlocal
cd /d "%~dp0frontend"

if not exist "node_modules" (
    echo Installing frontend packages...
    npm install
    if errorlevel 1 (
        echo npm install failed. Check Node.js/npm installation and internet connection.
        pause
        exit /b 1
    )
)

echo.
echo Starting SkillBridge AI frontend...
npm run dev
pause
