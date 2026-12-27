@echo off
rem solve_blocks_t: debug copy of solve_blocks with a per-job trace (BMN_TRACE=FILE). VS 2022 Build Tools.
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
cd /d "%~dp0"
cl /nologo /O2 /EHsc /openmp /std:c++17 solve_blocks_t.cpp /Fe:solve_blocks_t.exe
del solve_blocks_t.obj
