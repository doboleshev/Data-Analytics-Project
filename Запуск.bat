@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Запуск проекта сквозной аналитики...
".venv\Scripts\python.exe" run_all.py
echo.
echo Откройте файл output\dashboard.html
pause
