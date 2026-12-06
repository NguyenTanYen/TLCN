@echo off
chcp 65001 >nul
set PYTHONUTF8=1
title Do chat luong chuoi RAG
call "%~dp0cau_hinh.bat"
set "PY=%ROOT%\.venv\Scripts\python.exe"
if exist "%PY%" goto :co_venv
echo [!] Chua co .venv - chay scripts\cai_dat.bat truoc.
pause
exit /b 1

:co_venv
set "KQ=%ROOT%\docs\kiem_thu\rag"
if not exist "%KQ%\pdf" mkdir "%KQ%\pdf"
if exist "%ROOT%\..\nguon_tham_khao" copy /y "%ROOT%\..\nguon_tham_khao\*.pdf" "%KQ%\pdf\" >nul
cd /d "%ROOT%"
echo [1/3] Do tung giai doan: doi dinh dang, doc PDF, chia doan, kiem tra dung mon, BM25, cong tu khoa
"%PY%" tools\kiem_thu\do_tung_giai_doan_rag.py "%KQ%\pdf" --out "%KQ%\tung_giai_doan.json"
cd /d "%ROOT%\backend"
"%PY%" -c "import sentence_transformers" >nul 2>&1
if errorlevel 1 goto :khong_embedding
echo [2/3] Do tren bo cau hoi mau voi vecto MiniLM va kiem dinh thong ke
"%PY%" -m app.services.rag.evaluate "%KQ%\pdf" eval\rag_gold_mau.json --semantic 0.5,0.55,0.59 --validate --out "%KQ%\mau_minilm.json"
echo [3/3] Do tren bo cau hoi chuan cua mon Kho du lieu lon, neu thu muc PDF cua mon co tren may nay
if defined RAG_PDF_DIR "%PY%" -m app.services.rag.evaluate "%RAG_PDF_DIR%" eval\rag_gold.json --semantic 0.5,0.55,0.59 --validate --out "%KQ%\bdes_minilm.json"
goto :xong

:khong_embedding
echo [!] Chua cai sentence-transformers (requirements-semantic.txt) nen chua do duoc phan vecto nghia.

:xong
echo Ket qua nam trong %KQ%
pause
