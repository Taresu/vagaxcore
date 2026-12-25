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

set "UV_CMD="
where uv >nul 2>nul && set "UV_CMD=uv"
if not defined UV_CMD if exist "%USERPROFILE%\.local\bin\uv.exe" set "UV_CMD=%USERPROFILE%\.local\bin\uv.exe"
if not defined UV_CMD if exist "%LOCALAPPDATA%\Microsoft\WinGet\Links\uv.exe" set "UV_CMD=%LOCALAPPDATA%\Microsoft\WinGet\Links\uv.exe"
if not defined UV_CMD if exist "%USERPROFILE%\.cargo\bin\uv.exe" set "UV_CMD=%USERPROFILE%\.cargo\bin\uv.exe"

if not defined UV_CMD (
    where winget >nul 2>nul
    if not errorlevel 1 (
        echo [1/3] Instalando o uv pelo Windows ^(winget^)...
        winget install --id=astral-sh.uv -e --source winget --accept-source-agreements --accept-package-agreements
        where uv >nul 2>nul && set "UV_CMD=uv"
        if not defined UV_CMD if exist "%LOCALAPPDATA%\Microsoft\WinGet\Links\uv.exe" set "UV_CMD=%LOCALAPPDATA%\Microsoft\WinGet\Links\uv.exe"
        if not defined UV_CMD if exist "%USERPROFILE%\.local\bin\uv.exe" set "UV_CMD=%USERPROFILE%\.local\bin\uv.exe"
    )
)

if not defined UV_CMD (
    echo.
    echo Nao foi possivel localizar o uv automaticamente.
    echo Instale o uv manualmente seguindo o guia oficial:
    echo   https://docs.astral.sh/uv/getting-started/installation/
    echo Depois, abra novamente o iniciar-windows.bat.
    pause
    exit /b 1
)

echo [2/3] Preparando o ambiente local...
"%UV_CMD%" sync --inexact
if errorlevel 1 (
    echo.
    echo Erro ao preparar as dependencias. Verifique sua conexao com a internet.
    pause
    exit /b 1
)

echo [3/3] Abrindo o VagaXcore. O navegador abre quando ele estiver pronto.
echo Mantenha esta janela aberta enquanto usar o navegador.
echo Para encerrar, aperte Ctrl+C ou feche esta janela.
echo.
if not defined VAGAXCORE_NO_BROWSER set "VAGAXCORE_OPEN_BROWSER=1"

:run
set "VAGAXCORE_UPDATE_FILE=%CD%\.update\handoff.txt"
set "VAGAXCORE_RELOAD_EXIT_CODE=76"
"%UV_CMD%" run --no-sync python -m vagaxcore.cli serve %*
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
