@echo off
rem Build the all-positions cycle atlas (atlas.cpp). Needs VS 2022 Build Tools.
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
cd /d "%~dp0"
cl /nologo /O2 /EHsc /std:c++17 atlas.cpp /Fe:atlas.exe
