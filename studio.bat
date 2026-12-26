@echo off
rem Shorter to type on Windows:  .\studio reel talk.mp4
setlocal
set PYTHONUTF8=1
if exist "%~dp0.venv\Scripts\python.exe" (
  "%~dp0.venv\Scripts\python.exe" "%~dp0studio.py" %*
) else (
  python "%~dp0studio.py" %*
)
