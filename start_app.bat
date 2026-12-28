(
echo @echo off
echo setlocal
echo cd /d "%%~dp0"
echo.
echo if not exist ".venv\Scripts\python.exe" ^(
echo     echo [ERROR] .venv not found. Create it with: python -m venv .venv
echo     pause
echo     exit /b 1
echo ^)
echo.
echo curl -sf http://localhost:11434/api/tags ^>nul 2^>^&1
echo if errorlevel 1 ^(
echo     echo [WARN] Ollama is not responding on http://localhost:11434. Starting ollama serve...
echo     start "Ollama Server" cmd /k ollama serve
echo     timeout /t 3 /nobreak ^>nul
echo ^)
echo.
echo echo Starting AutoMovie AI App...
echo .venv\Scripts\python.exe main.py
echo pause
) > start_app.bat