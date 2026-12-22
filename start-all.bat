@echo off
start "SkillBridge Backend" cmd /k "%~dp0start-backend.bat"
start "SkillBridge Frontend" cmd /k "%~dp0start-frontend.bat"
timeout /t 8 >nul
start http://localhost:5173
