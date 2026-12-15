@echo off
setlocal
cd /d "%~dp0"
"%~dp0dist\NeuralLego.exe" --model atlas %*
