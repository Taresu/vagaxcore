@echo off
chcp 65001 >nul
cd /d "%~dp0"
title VagaXcore

echo ==================================================
echo   VagaXcore - Inicio rapido (Windows)
echo ==================================================
echo.

set "UV_CMD="
where uv >nul 2>nul && set "UV_CMD=uv"
if not defined UV_CMD if exist "%USERPROFILE%\.local\bin\uv.exe" set "UV_CMD=%USERPROFILE%\.local\bin\uv.exe"

if not defined UV_CMD (
    echo [1/3] Instalando o uv ^(gerenciador rapido de Python^)...
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    if exist "%USERPROFILE%\.local\bin\uv.exe" set "UV_CMD=%USERPROFILE%\.local\bin\uv.exe"
)

if not defined UV_CMD (
    echo.
    echo Nao foi possivel localizar o uv automaticamente.
    echo Feche esta janela, abra novamente o iniciar-windows.bat ou instale manualmente em:
    echo   https://docs.astral.sh/uv/getting-started/installation/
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

echo [3/3] Abrindo o VagaXcore em http://127.0.0.1:7433 ...
echo Mantenha esta janela aberta enquanto usar o navegador.
echo Para encerrar, aperte Ctrl+C ou feche esta janela.
echo.
if not defined VAGAXCORE_NO_BROWSER start "" /b powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 2; Start-Process 'http://127.0.0.1:7433'"

:run
set "VAGAXCORE_LAUNCHER=%TEMP%\vagaxcore-update-%RANDOM%%RANDOM%.cmd"
"%UV_CMD%" run vxcore serve %*
if errorlevel 76 goto failed
rem Exit code 75 means "finish the update and open again". The update replaces this file
rem while it runs, so everything until the jump must stay inside a single block.
if errorlevel 75 (
    call "%VAGAXCORE_LAUNCHER%"
    del "%VAGAXCORE_LAUNCHER%" >nul 2>nul
    goto run
)
if errorlevel 1 goto failed
exit /b 0

:failed
echo.
echo O servidor foi encerrado com erro.
pause
exit /b 1
