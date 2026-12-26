@echo off
chcp 65001 >nul
title UITTESTGEN - dong cua so nay la tat chuong trinh
cd /d "%~dp0"
set PYTHONUTF8=1
if not exist ".venv\Scripts\python.exe" (
  echo Chua cai dat. Bam dup cai-dat.bat truoc.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -c "import fastapi, uvicorn, dotenv, requests"
if errorlevel 1 (
  echo Thieu thu vien. Bam dup cai-dat.bat de cai lai.
  pause
  exit /b 1
)
echo Dang mo chuong trinh tai http://127.0.0.1:8000
start "" /b cmd /c "ping -n 5 127.0.0.1 >nul & start http://127.0.0.1:8000"
".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --log-level warning
echo.
echo Chuong trinh da dung. Neu bao cong 8000 dang dung thi chuong trinh da chay o cua so khac.
pause
