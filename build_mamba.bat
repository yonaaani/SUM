@echo off
call "D:\Programs\VisualStudio\IDE\VC\Auxiliary\Build\vcvars64.bat"
if errorlevel 1 (
    echo VCVARS FAILED
    exit /b 1
)
echo === cl.exe location ===
where cl
echo === Installing causal-conv1d ===
set NVCC_PREPEND_FLAGS=-allow-unsupported-compiler
set TORCH_CUDA_ARCH_LIST=8.6
set MAX_JOBS=2
set DISTUTILS_USE_SDK=1
"D:\yonaaani\Course-work\.venv\Scripts\pip.exe" install mamba-ssm==2.2.5 --no-build-isolation --no-cache-dir --no-deps -v
exit /b %errorlevel%
