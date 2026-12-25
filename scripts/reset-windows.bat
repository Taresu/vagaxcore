@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0.."
title VagaXcore - Reset de teste

set "PY_CMD="
set "PY_ARGS="
set "VENV_DIR=%CD%\.venv\"

py -3 --version >nul 2>nul
if not errorlevel 1 (
    set "PY_CMD=py"
    set "PY_ARGS=-3"
)

if not defined PY_CMD (
    for /f "delims=" %%P in ('where python 2^>nul') do (
        if not defined PY_CMD (
            echo "%%P" | findstr /i /c:"%VENV_DIR%" >nul
            if errorlevel 1 (
                "%%P" --version >nul 2>nul
                if not errorlevel 1 set "PY_CMD=%%P"
            )
        )
    )
)

if not defined PY_CMD (
    echo.
    echo Nao foi possivel encontrar um Python do sistema fora da pasta .venv.
    echo Instale o Python ou execute scripts\reset_windows.py manualmente.
    pause
    exit /b 1
)

"%PY_CMD%" %PY_ARGS% "%~dp0reset_windows.py" %*
set "EXIT_CODE=%ERRORLEVEL%"
echo.
if "%~1"=="" pause
exit /b %EXIT_CODE%
