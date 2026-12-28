@echo off
setlocal
cd /d "%~dp0"
if exist "restored\WE-Wiki-Complete\index.html" goto open
where py >nul 2>&1
if errorlevel 1 goto python
py -3 restore.py
if errorlevel 1 goto error
goto open
:python
python restore.py
if errorlevel 1 goto error
:open
start "" "%~dp0restored\WE-Wiki-Complete\index.html"
exit /b 0
:error
echo Restoration failed. Install Python 3 if needed, then run restore.py from this folder.
pause
exit /b 1
