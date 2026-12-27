@echo off
rem solve_blocks with BMN_JRULE and BMN_FIRST_JOB/BMN_LAST_JOB, as a separate program while solve_blocks.exe runs. VS 2022 Build Tools.
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
cd /d "%~dp0"
cl /nologo /O2 /EHsc /openmp /std:c++17 solve_blocks.cpp /Fe:solve_blocks_k.exe
del solve_blocks.obj
