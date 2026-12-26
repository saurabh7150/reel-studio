@echo off
rem Double-click me. Installs what Reel Studio needs, asks before each program, then tests everything.
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title Reel Studio setup
set PYTHONUTF8=1
echo.
echo   Reel Studio setup
echo   -----------------
echo   This checks for Python, Node, FFmpeg and Chrome, and offers to install what is missing.
echo.

call :find_python
if not defined PYEXE (
  call :offer "Python" Python.Python.3.12 https://www.python.org/downloads/
  call :find_python
)
if not defined PYEXE goto no_python
echo   ok   Python

call :need node "Node.js" OpenJS.NodeJS.LTS https://nodejs.org
call :need ffmpeg "FFmpeg" Gyan.FFmpeg https://www.gyan.dev/ffmpeg/builds/
call :need_chrome

echo.
echo   Installing the studio's own parts. The first time takes a while: about 2 GB with the speech model.
echo.
%PYEXE% studio.py setup
if errorlevel 1 goto failed
echo.
echo   Testing every part on this computer. This takes a few minutes.
echo.
%PYEXE% studio.py selftest
echo.
echo   Finished. The report is selftest-report.txt in this folder.
echo   To use the studio, open a terminal in this folder and type:  .\studio
goto end

:failed
echo.
echo   Setup stopped. The lines above say what is missing.
echo   Fix that, then double-click this file again. It continues where it stopped.
goto end

:no_python
echo.
echo   Python is needed first. Get it from https://www.python.org/downloads/
echo   and tick "Add python.exe to PATH" in its first window. Then double-click this file again.
goto end

:end
echo.
if not defined STUDIO_NO_PAUSE pause
exit /b

rem ---- helpers ----
:refresh_path
for /f "usebackq delims=" %%P in (`powershell -NoProfile -Command "[Environment]::GetEnvironmentVariable('Path','Machine')+';'+[Environment]::GetEnvironmentVariable('Path','User')"`) do set "PATH=%%P"
exit /b

:find_python
rem the Windows Store puts a fake python.exe in place, so each one is run, not only looked up
set "PYEXE="
for %%C in ("py -3" "python" "python3") do if not defined PYEXE call :try_python %%~C
if defined PYEXE exit /b
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*" "%ProgramFiles%\Python3*") do if not defined PYEXE if exist "%%~D\python.exe" call :try_python "%%~D\python.exe"
exit /b

:try_python
%* -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul
if not errorlevel 1 set PYEXE=%*
exit /b

:need
where %1 >nul 2>nul
if not errorlevel 1 (
  echo   ok   %~2
  exit /b
)
call :offer %2 %3 %4
where %1 >nul 2>nul
if not errorlevel 1 echo   ok   %~2
exit /b

:need_chrome
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" goto have_chrome
if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" goto have_chrome
if exist "%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe" goto have_chrome
if exist "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" goto have_chrome
call :offer "Google Chrome" Google.Chrome https://www.google.com/chrome
exit /b
:have_chrome
echo   ok   Chrome or Edge
exit /b

:offer
rem %1 name, %2 winget id, %3 web page
echo.
echo   %~1 is missing.
where winget >nul 2>nul
if errorlevel 1 (
  echo   Install it from %~3 and double-click this file again.
  exit /b
)
set "ANSWER=y"
set /p "ANSWER=  Install %~1 now? [Y/n] "
if /i not "%ANSWER:~0,1%"=="y" exit /b
winget install -e --id %~2 --accept-source-agreements --accept-package-agreements
call :refresh_path
exit /b
