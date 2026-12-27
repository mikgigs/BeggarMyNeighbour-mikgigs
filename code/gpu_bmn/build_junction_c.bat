@echo off
rem solve_junction_c: solve_junction with plus BMN_JOB_LIMIT deferral and BMN_SPLIT_LIST/BMN_SPLIT_SEEN splitting (2026-11-18). VS 2022 Build Tools.
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
cd /d "%~dp0"
cl /nologo /O2 /EHsc /openmp /std:c++17 solve_junction_c.cpp /Fe:solve_junction_c.exe
del solve_junction_c.obj
