@echo off
setlocal EnableExtensions
title FactoryOS setup
cd /d "%~dp0"
if not exist "setup_desktop.py" goto :notextracted

echo Looking for Python 3.10 or newer...
set "PY="
call :try py -3
call :try python
call :try python3
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*" "%ProgramFiles%\Python3*" "%USERPROFILE%\anaconda3" "%USERPROFILE%\miniconda3" "%LOCALAPPDATA%\anaconda3" "%ProgramData%\anaconda3" "%ProgramData%\miniconda3") do if exist "%%~fD\python.exe" call :try "%%~fD\python.exe"
if not defined PY goto :nopython

:run
echo Found: %PY%
%PY% --version
echo.
%PY% setup_desktop.py
if errorlevel 1 goto :failed
echo.
pause
exit /b 0

:try
rem Use the first Python that actually runs and is 3.10 or newer.
if defined PY exit /b 0
%* -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if not errorlevel 1 set "PY=%*"
exit /b 0

:nopython
echo.
echo Python 3.10 or newer was not found on this computer.
winget --version >nul 2>&1
if errorlevel 1 goto :manual
choice /c YN /m "Install Python 3.12 now (recommended)"
if errorlevel 2 goto :manual
winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" call :try "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if defined PY goto :run
echo.
echo Python was installed but this window cannot see it yet. Close this window and run Install FactoryOS.cmd again.
pause
exit /b 1

:manual
echo Install Python from https://www.python.org/downloads/
echo During installation tick "Add python.exe to PATH", then run Install FactoryOS.cmd again.
pause
exit /b 1

:notextracted
echo setup_desktop.py was not found next to this file.
echo Extract the whole ZIP first (right-click the ZIP, choose Extract All),
echo then run Install FactoryOS.cmd from the extracted folder.
pause
exit /b 1

:failed
echo.
echo Setup did not finish. Read the message above, fix it, and run this file again.
pause
exit /b 1
