@echo off
rem Windows wrapper for sf2v_patcher.py (needs Python 3 from python.org or the Microsoft Store).
rem Usage:  apply_patches.bat "C:\path\to\Strike Fighters 2" --all
rem         apply_patches.bat "C:\path\to\Strike Fighters 2" --restore
rem Or drag your Strike Fighters 2 folder onto this file to apply everything.
setlocal
set "HERE=%~dp0"
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
  echo Python 3 was not found. Install it from https://www.python.org/downloads/ and try again.
  pause
  exit /b 1
)
if "%~1"=="" (
  echo Usage: %~nx0 "GAME FOLDER" [--all] [--ultrawide] [--nominimize] [--borderless] [--fov] [--restore]
  echo Tip: you can also drag the Strike Fighters 2 folder onto this file to apply all patches.
  pause
  exit /b 1
)
set "ARGS=%*"
if "%~2"=="" set "ARGS=%1 --all"
%PY% "%HERE%sf2v_patcher.py" %ARGS%
echo.
pause
