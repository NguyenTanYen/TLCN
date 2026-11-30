@echo off
chcp 65001 >nul
set PYTHONUTF8=1
title He thong phan tich CDR - goi y hoc lieu
call "%~dp0cau_hinh.bat"
set "PY=%ROOT%\.venv\Scripts\python.exe"
if exist "%PY%" goto :co_venv
echo [!] Chua co .venv - chay scripts\cai_dat.bat truoc.
pause
exit /b 1

:co_venv
cd /d "%ROOT%\backend"
"%PY%" -c "import sentence_transformers, torch" >nul 2>&1
if not errorlevel 1 goto :da_co_embedding
echo [1/3] Cai thu vien embedding torch + sentence-transformers - lan dau mat vai phut, can Internet...
"%PY%" -m pip install -r requirements-semantic.txt --extra-index-url https://download.pytorch.org/whl/cpu
if errorlevel 1 echo [!] Cai embedding loi - he thong van chay, nhung chi dung BM25 + cong tu khoa.
goto :chuan_bi

:da_co_embedding
echo [1/3] Thu vien embedding da co.

:chuan_bi
echo [2/3] Cap nhat CSDL, nap mo hinh MiniLM, tinh vector hoc lieu, kiem tra Ollama...
echo       Lan dau tai mo hinh khoang 470 MB tu Internet.
"%PY%" -m app.cli chuan-bi-rag

echo [3/3] He thong chay tai http://localhost:%APP_PORT% - giu cua so nay khi dang dung.
for /f "tokens=5" %%p in ('netstat -ano ^| findstr /r /c:"127.0.0.1:%APP_PORT% .*LISTENING"') do taskkill /F /PID %%p >nul 2>&1
start "" "http://localhost:%APP_PORT%"
"%PY%" -m uvicorn app.main:app --host 127.0.0.1 --port %APP_PORT%
pause
