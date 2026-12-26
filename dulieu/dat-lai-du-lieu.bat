@echo off
cd /d "%~dp0"
if not exist cstt-mau.db goto thieu
if exist cstt.db copy /Y cstt.db cstt-truoc-khi-dat-lai.db >nul
copy /Y cstt-mau.db cstt.db >nul
if errorlevel 1 goto loi
echo Da dat lai du lieu mau: 3 sinh vien mo phong, 13 de, 12 bai lam.
echo Du lieu cu nam o cstt-truoc-khi-dat-lai.db.
goto het
:thieu
echo Khong thay file cstt-mau.db trong thu muc nay.
goto het
:loi
echo Chua dat lai duoc. Tat chuong trinh roi chay lai file nay.
:het
pause
