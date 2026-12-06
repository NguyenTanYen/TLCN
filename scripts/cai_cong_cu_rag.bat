@echo off
chcp 65001 >nul
set PYTHONUTF8=1
title Cai cong cu do chat luong RAG
call "%~dp0cau_hinh.bat"
set "PY=%ROOT%\.venv\Scripts\python.exe"
if exist "%PY%" goto :co_venv
echo [!] Chua co .venv - chay scripts\cai_dat.bat truoc.
pause
exit /b 1

:co_venv
where winget >nul 2>&1
if errorlevel 1 goto :khong_winget

where soffice >nul 2>&1
if not errorlevel 1 goto :co_soffice
echo [1/4] Cai LibreOffice (doi Word/PowerPoint sang PDF) - dong y quyen quan tri neu duoc hoi
winget install -e --id TheDocumentFoundation.LibreOffice --accept-package-agreements --accept-source-agreements
:co_soffice

where tesseract >nul 2>&1
if not errorlevel 1 goto :co_tesseract
echo [2/4] Cai Tesseract OCR (doc PDF quet) - dong y quyen quan tri neu duoc hoi
winget install -e --id UB-Mannheim.TesseractOCR --accept-package-agreements --accept-source-agreements
:co_tesseract

call "%~dp0cau_hinh.bat"
if exist "%ROOT%\backend\tessdata\vie.traineddata" goto :co_vie
echo [3/4] Tai du lieu tieng Viet cho Tesseract vao backend\tessdata
if not exist "%ROOT%\backend\tessdata" mkdir "%ROOT%\backend\tessdata"
powershell -NoProfile -Command "Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/tesseract-ocr/tessdata_fast/raw/main/vie.traineddata' -OutFile '%ROOT%\backend\tessdata\vie.traineddata'"
:co_vie

"%PY%" -c "import sentence_transformers" >nul 2>&1
if not errorlevel 1 goto :co_st
echo [4/4] Cai sentence-transformers (vecto nghia MiniLM, khoang 200 MB; mo hinh 470 MB tai o lan dung dau)
"%PY%" -m pip install -r "%ROOT%\backend\requirements-semantic.txt" --extra-index-url https://download.pytorch.org/whl/cpu
:co_st

call "%~dp0cau_hinh.bat"
echo.
echo Kiem tra:
where soffice 2>nul || echo   [!] Chua thay soffice
where tesseract 2>nul || echo   [!] Chua thay tesseract
if exist "%ROOT%\backend\tessdata\vie.traineddata" (echo   Tieng Viet cho Tesseract: co) else (echo   [!] Chua co vie.traineddata)
"%PY%" -c "import sentence_transformers; print('  sentence-transformers:', sentence_transformers.__version__)" 2>nul || echo   [!] Chua cai sentence-transformers
echo.
echo Xong. Chay lai scripts\do_chat_luong_rag.bat de do day du.
pause
exit /b 0

:khong_winget
echo [!] May khong co winget. Cai thu cong:
echo     LibreOffice  https://www.libreoffice.org/download
echo     Tesseract    https://github.com/UB-Mannheim/tesseract/wiki
echo Roi chay lai tep nay de tai tieng Viet va sentence-transformers.
pause
exit /b 1
