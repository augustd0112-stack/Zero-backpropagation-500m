@echo off
setlocal
cd /d "%~dp0"
if not exist "models\chat-500m.npz" exit /b 1
if exist ".pack\Scripts\python.exe" (
  ".pack\Scripts\python.exe" -m PyInstaller --noconfirm --onefile --windowed --name NeuralLegoChat --add-binary "turn.dll;." --add-data "models/chat-500m.npz;models" chat.py
) else (
  py -3 -m PyInstaller --noconfirm --onefile --windowed --name NeuralLegoChat --add-binary "turn.dll;." --add-data "models/chat-500m.npz;models" chat.py
)
