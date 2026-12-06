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
set "SEM="
"%PY%" -c "import sentence_transformers" >nul 2>&1
if errorlevel 1 goto :khong_embedding
set "SEM=--semantic 0.5,0.55,0.59 --validate"
goto :tiep
:khong_embedding
echo [!] Chua cai sentence-transformers: chay scripts\cai_cong_cu_rag.bat de do ca phan vecto nghia.
:tiep
if not defined RAG_PDF_DIR if exist "%ROOT%\..\tai_lieu_kho_du_lieu" set "RAG_PDF_DIR=%ROOT%\..\tai_lieu_kho_du_lieu"
if not exist "%KQ%\pdf" mkdir "%KQ%\pdf"
if exist "%ROOT%\..\nguon_tham_khao" copy /y "%ROOT%\..\nguon_tham_khao\*.pdf" "%KQ%\pdf\" >nul
cd /d "%ROOT%\backend"
echo [1/4] Do tung giai doan: doi dinh dang, doc PDF, chia doan, kiem tra dung mon, BM25, cong tu khoa
"%PY%" ..\tools\kiem_thu\do_tung_giai_doan_rag.py "%KQ%\pdf" --out "%KQ%\tung_giai_doan.json"
echo [2/4] Do tren bo cau hoi mau (bai giang HQTCSDL va tai lieu nhieu)
"%PY%" -m app.services.rag.evaluate "%KQ%\pdf" eval\rag_gold_mau.json %SEM% --out "%KQ%\mau.json"
if defined RAG_PDF_DIR goto :do_kdl
echo [!] Khong thay thu muc tai lieu mon Kho du lieu: dat RAG_PDF_DIR hoac de tai lieu o ..\tai_lieu_kho_du_lieu
goto :xong
:do_kdl
echo [3/4] Do tren tai lieu mon Kho du lieu (DAWH430784): 5 tai lieu, 26 cau hoi cua giang vien - mat vai phut den vai chuc phut
"%PY%" -m app.services.rag.evaluate "%RAG_PDF_DIR%" eval\rag_gold_dwh.json %SEM% --out "%KQ%\kho_du_lieu.json"
echo [4/4] Do buoc G8: mo hinh Ollama viet loi giai thich co trich nguon (can bat Ollama, mat vai chuc phut)
"%PY%" -m app.services.rag.evaluate_explain "%RAG_PDF_DIR%" eval\rag_gold_dwh.json --out "%KQ%\giai_thich.json"

:xong
echo Ket qua nam trong %KQ%
pause
