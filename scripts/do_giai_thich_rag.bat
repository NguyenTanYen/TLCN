@echo off
chcp 65001 >nul
set PYTHONUTF8=1
title Do buoc G8 - loi giai thich bang Ollama
call "%~dp0cau_hinh.bat"
set "PY=%ROOT%\.venv\Scripts\python.exe"
if exist "%PY%" goto :co_venv
echo [!] Chua co .venv - chay scripts\cai_dat.bat truoc.
pause
exit /b 1

:co_venv
if not defined RAG_LLM_MODEL set "RAG_LLM_MODEL=qwen2.5:7b-instruct"
if not defined RAG_PDF_DIR if exist "%ROOT%\..\tai_lieu_kho_du_lieu" set "RAG_PDF_DIR=%ROOT%\..\tai_lieu_kho_du_lieu"
if defined RAG_PDF_DIR goto :co_tai_lieu
echo [!] Khong thay thu muc tai lieu mon Kho du lieu: dat RAG_PDF_DIR hoac de tai lieu o ..\tai_lieu_kho_du_lieu
pause
exit /b 1

:co_tai_lieu
where ollama >nul 2>&1
if not errorlevel 1 goto :co_ollama
where winget >nul 2>&1
if errorlevel 1 goto :khong_ollama
echo [1/3] Cai Ollama - dong y quyen quan tri neu duoc hoi, sau do mo lai cua so nay
winget install -e --id Ollama.Ollama --accept-package-agreements --accept-source-agreements
echo Da cai xong Ollama. Dong cua so nay roi chay lai tep nay.
pause
exit /b 0

:khong_ollama
echo [!] Chua co Ollama: tai tai https://ollama.com/download roi chay lai tep nay.
pause
exit /b 1

:co_ollama
powershell -NoProfile -Command "try { Invoke-WebRequest -UseBasicParsing -TimeoutSec 3 http://127.0.0.1:11434/api/tags | Out-Null; exit 0 } catch { exit 1 }"
if not errorlevel 1 goto :ollama_chay
echo [1/3] Bat Ollama
start "" /min ollama serve
timeout /t 8 /nobreak >nul
:ollama_chay

ollama list | findstr /b /c:"%RAG_LLM_MODEL%" >nul
if not errorlevel 1 goto :co_mo_hinh
echo [2/3] Tai mo hinh %RAG_LLM_MODEL% (khoang 4,7 GB, chi lam mot lan)
ollama pull %RAG_LLM_MODEL%
:co_mo_hinh

set "KQ=%ROOT%\docs\kiem_thu\rag"
cd /d "%ROOT%\backend"
echo [3/3] Do 26 cau hoi cua mon Kho du lieu o hai dieu kien (trang gan nhan, trang tim duoc) - mat vai chuc phut neu khong co GPU
"%PY%" -m app.services.rag.evaluate_explain "%RAG_PDF_DIR%" eval\rag_gold_dwh.json --out "%KQ%\giai_thich.json"
echo Ket qua nam trong %KQ%\giai_thich.json
pause
