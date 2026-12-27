@echo off
rem Build the exhaustive small-deck GPU search. Needs VS 2022 Build Tools and CUDA 13.x.
rem Optional first argument: output exe name (default bmn_small.exe).
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
cd /d "%~dp0"
set OUT=%1
if "%OUT%"=="" set OUT=bmn_small.exe
"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v13.4\bin\nvcc.exe" -O3 -arch=sm_120 -DUSE_CUDA -DNDEBUG -o %OUT% bmn_small.cu
