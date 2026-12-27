@echo off
rem solve_junction_r: solve_junction with BMN_FIRST_JOB / BMN_LAST_JOB job ranges (2026-11-17). VS 2022 Build Tools.
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
cd /d "%~dp0"
cl /nologo /O2 /EHsc /openmp /std:c++17 solve_junction_r.cpp /Fe:solve_junction_r.exe
del solve_junction_r.obj
