@echo off
rem Build the minimal-hand complete search (linux/minhand_enum2.cu). Needs VS 2022 Build Tools and CUDA 13.x.
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
cd /d "%~dp0"
"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v13.4\bin\nvcc.exe" -O3 -arch=sm_120 -o minhand_enum2.exe minhand_enum2.cu
