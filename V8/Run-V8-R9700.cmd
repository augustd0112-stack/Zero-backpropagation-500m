@echo off
setlocal
cd /d "%~dp0"
set "OPENBLAS_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
"%~dp0dist\Zero-backpropagation-500m-V8.exe" --require-gpu %*
exit /b %errorlevel%
