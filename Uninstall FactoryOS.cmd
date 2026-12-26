@echo off
setlocal EnableExtensions
title FactoryOS uninstall
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=py -3"
%PY% setup_desktop.py --remove
pause
