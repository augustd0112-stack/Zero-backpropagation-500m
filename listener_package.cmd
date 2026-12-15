@echo off
setlocal
cd /d "%~dp0"
if not exist "models\listener-500m.npz" exit /b 1
set "PY=py -3"
if exist ".pack\Scripts\python.exe" set "PY=.pack\Scripts\python.exe"
%PY% -m PyInstaller --noconfirm --onefile --windowed --name NeuralLegoListener --add-binary "turn.dll;." --add-data "models/listener-500m.npz;models" listener.py
