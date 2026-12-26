@echo off
chcp 65001 >nul
title Cai dat UITTESTGEN
cd /d "%~dp0"
set PYTHONUTF8=1
set PY=
py -3.12 -c "" >nul 2>&1 && set PY=py -3.12
if not defined PY py -3 -c "import sys; sys.exit(sys.version_info < (3, 12))" >nul 2>&1 && set PY=py -3
if not defined PY python -c "import sys; sys.exit(sys.version_info < (3, 12))" >nul 2>&1 && set PY=python
if not defined PY (
  echo Khong thay Python 3.12 tro len. Tai o https://www.python.org/downloads/
  echo Khi cai, nho tich o "Add python.exe to PATH", roi chay lai file nay.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Dang tao moi truong ao .venv
  %PY% -m venv .venv
  if errorlevel 1 goto loi
)
echo Dang cai thu vien
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto loi
echo.
echo Cai dat xong. Bam dup chay-demo.bat de mo chuong trinh.
pause
exit /b 0
:loi
echo.
echo Cai dat chua duoc. Kiem tra mang roi chay lai file nay.
pause
exit /b 1
