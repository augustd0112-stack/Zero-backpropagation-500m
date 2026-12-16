@echo off
setlocal
cd /d "%~dp0"
set "OPENBLAS_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
if exist "dist\Zero-backpropagation-500m-V8-Experimental.exe" (
    "dist\Zero-backpropagation-500m-V8-Experimental.exe" --terminal %*
) else (
    py -3.12 -B v8_radeon.py --terminal %*
)
exit /b %errorlevel%
