@echo off
title Painel Manhwa - NPM
cls

:: Navega até o diretório do frontend
cd /d "%~dp0painel"

:: Verifica se a pasta node_modules existe. Se não existir, avisa o usuário.
if not exist node_modules (
    echo [AVISO] Pasta node_modules nao encontrada.
    echo [INFO] Tentando rodar npm install...
    call npm install
)

echo [INFO] Iniciando o painel em http://localhost:3001
echo.

:: O comando 'call' é necessário para que o script não feche ao iniciar o npm
call npm run dev

:: Se o processo parar, a janela continua aberta para ver o log de erro
pause