@echo off
setlocal
chcp 65001 >nul
rem pushd also works when the folder is on the network.
pushd "%~dp0"
title VagaXcore

echo ==================================================
echo   VagaXcore - Inicio rapido (Windows)
echo ==================================================
echo.

set "PROJECT_DIR=%CD%"
if exist "%CD%\app\pyproject.toml" set "PROJECT_DIR=%CD%\app"

set "UV_CMD="
where uv >nul 2>nul && set "UV_CMD=uv"
if not defined UV_CMD if exist "%USERPROFILE%\.local\bin\uv.exe" set "UV_CMD=%USERPROFILE%\.local\bin\uv.exe"
if not defined UV_CMD if exist "%LOCALAPPDATA%\Microsoft\WinGet\Packages\astral-sh.uv_Microsoft.Winget.Source_8wekyb3d8bbwe\uv.exe" set "UV_CMD=%LOCALAPPDATA%\Microsoft\WinGet\Packages\astral-sh.uv_Microsoft.Winget.Source_8wekyb3d8bbwe\uv.exe"
if not defined UV_CMD if exist "%LOCALAPPDATA%\Microsoft\WinGet\Links\uv.exe" set "UV_CMD=%LOCALAPPDATA%\Microsoft\WinGet\Links\uv.exe"
if not defined UV_CMD if exist "%USERPROFILE%\.cargo\bin\uv.exe" set "UV_CMD=%USERPROFILE%\.cargo\bin\uv.exe"

set "SYS_PY="
set "SYS_PY_ARGS="
if not defined UV_CMD (
    py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>nul
    if not errorlevel 1 (
        set "SYS_PY=py"
        set "SYS_PY_ARGS=-3"
    )
)
if not defined UV_CMD if not defined SYS_PY (
    for /f "delims=" %%P in ('where python 2^>nul') do (
        if not defined SYS_PY (
            echo "%%P" | findstr /i /c:"%PROJECT_DIR%\.venv\" >nul
            if errorlevel 1 (
                "%%P" -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>nul
                if not errorlevel 1 set "SYS_PY=%%P"
            )
        )
    )
)

if not defined UV_CMD if not defined SYS_PY (
    echo Para abrir o VagaXcore pela primeira vez, instale o uv ^(recomendado^) ou Python 3.12+:
    echo.
    echo   Opcao 1 ^(mais rapida^): abra o Terminal do Windows e execute:
    echo     winget install --id=astral-sh.uv -e
    echo.
    echo   Opcao 2: baixe o Python 3.12+ em:
    echo     https://www.python.org/downloads/
    echo.
    echo Depois, feche esta janela e abra novamente o iniciar-windows.bat.
    pause
    exit /b 1
)

echo [1/2] Preparando o ambiente local...
if defined UV_CMD (
    "%UV_CMD%" sync --inexact --frozen --project "%PROJECT_DIR%"
) else (
    if not exist "%PROJECT_DIR%\.venv\Scripts\python.exe" (
        "%SYS_PY%" %SYS_PY_ARGS% -m venv "%PROJECT_DIR%\.venv"
    )
    if not errorlevel 1 (
        if exist "%PROJECT_DIR%\requirements-lock.txt" (
            "%PROJECT_DIR%\.venv\Scripts\python.exe" -m pip install --disable-pip-version-check --quiet --require-hashes -r "%PROJECT_DIR%\requirements-lock.txt" -r "%PROJECT_DIR%\requirements-build.txt"
            if not errorlevel 1 (
                "%PROJECT_DIR%\.venv\Scripts\python.exe" -m pip install --disable-pip-version-check --quiet --no-deps --no-build-isolation -e "%PROJECT_DIR%"
            )
        ) else (
            "%PROJECT_DIR%\.venv\Scripts\python.exe" -m pip install --disable-pip-version-check --quiet -e "%PROJECT_DIR%"
        )
    )
)
if errorlevel 1 (
    echo.
    echo Erro ao preparar as dependencias. Verifique sua conexao com a internet.
    pause
    exit /b 1
)

echo [2/2] Abrindo o VagaXcore. O navegador abre quando ele estiver pronto.
echo Mantenha esta janela aberta enquanto usar o navegador.
echo Para encerrar, aperte Ctrl+C ou feche esta janela.
echo.
if not defined VAGAXCORE_NO_BROWSER set "VAGAXCORE_OPEN_BROWSER=1"

:run
set "VAGAXCORE_UPDATE_FILE=%CD%\.update\handoff.txt"
set "VAGAXCORE_RELOAD_EXIT_CODE=76"
if defined UV_CMD (
    "%UV_CMD%" run --no-sync --project "%PROJECT_DIR%" python -m vagaxcore.cli serve %*
) else (
    "%PROJECT_DIR%\.venv\Scripts\python.exe" -m vagaxcore.cli serve %*
)
set "EXIT_CODE=%ERRORLEVEL%"
rem Exit code 75 means "finish the update and open again". Exit code 76 means "reload in place".
rem The update replaces this file while it runs, so everything until the jump must stay inside a single block.
if "%EXIT_CODE%"=="75" (
    set "VAGAXCORE_OPEN_BROWSER="
    if not exist "%VAGAXCORE_UPDATE_FILE%" goto lost
    for /f "usebackq tokens=1-3 delims=|" %%A in ("%VAGAXCORE_UPDATE_FILE%") do "%%A" -I "%%B" "%%C"
    goto run
)
if "%EXIT_CODE%"=="76" (
    set "VAGAXCORE_OPEN_BROWSER="
    goto run
)
rem Ctrl+C is the normal way to close it.
if "%EXIT_CODE%"=="0" exit /b 0
if "%EXIT_CODE%"=="-1073741510" exit /b 0
goto failed

:lost
echo.
echo A atualizacao nao foi concluida: o arquivo da atualizacao nao foi encontrado.
echo Abra o VagaXcore de novo para continuar na versao atual.
pause
exit /b 1

:failed
echo.
echo O servidor foi encerrado com erro. Codigo: %EXIT_CODE%
pause
exit /b 1
