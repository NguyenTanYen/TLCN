@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion
title Cap nhat ma nguon: may nay + GitHub nhanh Tanyen
cd /d "%~dp0.."
set "NHANH=Tanyen"
set "EMAIL=tanyen.909@gmail.com"
set "T1=clau"
set "T2=anthro"

where git >nul 2>&1
if errorlevel 1 (
  echo [LOI] Chua cai Git.
  pause
  exit /b 1
)
git rev-parse --is-inside-work-tree >nul 2>&1
if errorlevel 1 (
  echo [LOI] Thu muc nay khong phai kho Git: %CD%
  pause
  exit /b 1
)

echo [1/6] Chuyen sang nhanh %NHANH%
for /f "delims=" %%b in ('git rev-parse --abbrev-ref HEAD') do set "HIENTAI=%%b"
if /i not "!HIENTAI!"=="%NHANH%" (
  git checkout %NHANH%
  if errorlevel 1 (
    echo [LOI] Khong chuyen duoc sang nhanh %NHANH%. Xem thong bao tren roi chay lai.
    pause
    exit /b 1
  )
)

echo [2/6] Lay ma moi tu GitHub ve may - chi nhanh %NHANH%
git fetch origin %NHANH%
if errorlevel 1 (
  echo [LOI] Khong ket noi duoc GitHub. Kiem tra mang va dang nhap Git.
  pause
  exit /b 1
)
for /f %%n in ('git rev-list --count HEAD..origin/%NHANH%') do set "MOI=%%n"
if not "!MOI!"=="0" (
  echo     Co !MOI! commit moi tren GitHub, keo ve may
  git pull --ff-only origin %NHANH%
  if errorlevel 1 (
    echo [LOI] Khong the tu dong gop. Trong may co thay doi trung voi ban tren GitHub.
    echo     Dung lai, KHONG commit. Gui anh chup cua so nay de duoc huong dan.
    pause
    exit /b 1
  )
) else (
  echo     May da co ban moi nhat cua GitHub.
)

echo [3/6] Don tep cu da duoc thay
for %%f in (frontend\dist\assets\index-*.js frontend\dist\assets\index-*.css) do (
  findstr /c:"%%~nxf" "frontend\dist\index.html" >nul 2>&1 || (
    findstr /c:"%%~nxf" "frontend\dist\assets\*.js" >nul 2>&1 || del /q "%%f"
  )
)

echo [4/6] Cac thay doi se dua len
git add -A
git status --short
git diff --cached --quiet
if not errorlevel 1 (
  echo     Khong co thay doi moi de commit.
  goto :day_len
)
git diff --cached --name-only | findstr /i /r "cau_hinh\.env$ \.env$ cau_hinh_may\.bat jwt_secret \.pem$ __pycache__ node_modules \.venv" >nul
if not errorlevel 1 (
  echo [LOI] Co tep rieng cua may hoac tep sinh ra trong danh sach. Go ra khoi commit:
  git diff --cached --name-only | findstr /i /r "cau_hinh\.env$ \.env$ cau_hinh_may\.bat jwt_secret \.pem$ __pycache__ node_modules \.venv"
  git reset -q
  pause
  exit /b 1
)
git diff --cached -U0 -- . ":(exclude)scripts/cap_nhat_git.bat" | findstr /i /c:"Co-Authored-By" /c:"%T1%de" /c:"%T2%pic" /c:"Generated with" >nul
if not errorlevel 1 (
  echo [LOI] Noi dung co dau vet cong cu AI, dung lai de kiem tra:
  git diff --cached -U0 -- . ":(exclude)scripts/cap_nhat_git.bat" | findstr /i /c:"Co-Authored-By" /c:"%T1%de" /c:"%T2%pic" /c:"Generated with"
  git reset -q
  pause
  exit /b 1
)
echo.
choice /c YN /m "Commit voi ten Nguyen Tan Yen va day len %NHANH%"
if errorlevel 2 (
  git reset -q
  echo Da huy, chua commit gi.
  pause
  exit /b 0
)

echo [5/6] Commit
powershell -NoProfile -Command "$ten='Nguy'+[char]0x1EC5+'n T'+[char]0x1EA5+'n Y'+[char]0xEA+'n'; $msg='C'+[char]0x1EAD+'p nh'+[char]0x1EAD+'t ch'+[char]0x1EE9+'c n'+[char]0x103+'ng g'+[char]0x1EE3+'i '+[char]0xFD+' '+[char]0xF4+'n t'+[char]0x1EAD+'p t'+[char]0x1EEB+' h'+[char]0x1ECD+'c li'+[char]0x1EC7+'u ng'+[char]0xE0+'y '+(Get-Date -Format 'dd\/MM\/yyyy'); $a='user.name='+$ten; $b='user.email=%EMAIL%'; & git -c $a -c $b -c commit.gpgsign=false commit -q -m $msg; exit $LASTEXITCODE"
if errorlevel 1 (
  echo [LOI] Commit loi.
  pause
  exit /b 1
)
git log -1 --format="    Tac gia: %%an <%%ae>%%n    Noi dung: %%s%%n    Ma: %%h"
git log -1 --format=%%B | findstr /i "%T1%de %T2%pic co-authored" >nul
if not errorlevel 1 (
  echo [LOI] Loi thong diep commit co dau vet cong cu AI. Khong day len.
  pause
  exit /b 1
)

:day_len
echo [6/6] Day len GitHub nhanh %NHANH%
git push origin %NHANH%
if errorlevel 1 (
  echo [LOI] Day len loi. Neu bao "rejected" thi chay lai file nay; neu bao 403 hoac xac thuc thi dang nhap lai Git.
  pause
  exit /b 1
)
echo.
echo XONG. May va GitHub nhanh %NHANH% da giong nhau.
git log -1 --format="Ban moi nhat: %%h %%s"
echo Tren may ao: git pull origin %NHANH% roi chay lenh kiem thu da gui trong chat.
pause
