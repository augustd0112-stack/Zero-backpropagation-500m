@echo off
setlocal
cd /d "%~dp0"
if not exist "models\v7-500m.npz" exit /b 1
set "PY=py -3"
if exist ".pack\Scripts\python.exe" set "PY=.pack\Scripts\python.exe"
%PY% -m PyInstaller --noconfirm --onefile --console --name Zero-backpropagation-500m-V7 --add-binary "turn.dll;." --add-data "models/v7-500m.npz;models" v7.py
