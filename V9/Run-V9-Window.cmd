@echo off
setlocal
cd /d "%~dp0"
set "OPENBLAS_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
if exist "dist\Zero-backpropagation-500m-V9.exe" (
    "dist\Zero-backpropagation-500m-V9.exe" --window %*
) else (
    py -3.12 -B v8_radeon.py --window %*
)
exit /b %errorlevel%

