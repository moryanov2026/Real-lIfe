@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Проверявам нужните библиотеки...
python -c "import numpy, scipy, PIL, pygame" 2>nul || python -m pip install numpy scipy pillow pygame-ce
python mazhe_redaktor.py
if errorlevel 1 pause
