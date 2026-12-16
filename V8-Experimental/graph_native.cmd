@echo off
setlocal
cd /d "%~dp0"
if not defined VSCMD_VER (
  for /f "usebackq tokens=*" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VSHOME=%%i"
)
if not defined VSCMD_VER call "%VSHOME%\VC\Auxiliary\Build\vcvars64.bat" >nul
cl /nologo /O2 /MT /LD build\ggraph.c /Fe:build\ggraph.dll

