@echo off
REM Envia os .cbz de D:\Manhwas para a pasta "Manhwas" do Google Drive (remote rclone "gdrive").
REM So sobe capitulos que ainda nao estao no Drive; nunca apaga nada (nem local, nem no Drive).
REM
REM Uso:
REM   enviaDrive.bat                         -> todos os manhwas
REM   enviaDrive.bat "Eleceed" "Lookism"     -> so os titulos informados (nome da pasta em D:\Manhwas)
REM   Com a variavel DRY=1 definida antes, so simula (nao envia nada).
chcp 65001 >nul
setlocal

if "%DOWNLOAD_DIR%"=="" set "DOWNLOAD_DIR=D:\Manhwas"
set "FLAGS=--include *.cbz --ignore-existing --transfers 4 --drive-chunk-size 64M --stats-one-line --stats 10s -v"
if "%DRY%"=="1" set "FLAGS=%FLAGS% --dry-run"

if "%~1"=="" (
    rclone copy "%DOWNLOAD_DIR%" "gdrive:" %FLAGS%
    goto :fim
)

:loop
if "%~1"=="" goto :fim
if not exist "%DOWNLOAD_DIR%\%~1\" (
    echo [ERRO] Pasta nao encontrada: "%DOWNLOAD_DIR%\%~1"
) else (
    echo === %~1 ===
    rclone copy "%DOWNLOAD_DIR%\%~1" "gdrive:%~1" %FLAGS%
)
shift
goto :loop

:fim
endlocal
