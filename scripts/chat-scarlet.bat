@echo off
title Daiwa Scarlet 2B v3.1 - llama.cpp (Pure CPU)

for %%I in ("%~dp0..") do set "REPO_ROOT=%%~fI"
set "ENGINE=C:\AI\llama-cpp\llama-cli.exe"
set "MODEL=C:\AI\llm-hub\models\personas\Daiwa-Scarlet-2B-v3.1-Q6_K.gguf"
set "SYS_FILE=%REPO_ROOT%\datasets\v3_1\daiwa_scarlet_system_v3.txt"

if not exist "%ENGINE%" (
    echo [ERROR] Engine %ENGINE% tidak ditemukan!
    pause
    exit /b 1
)

if not exist "%MODEL%" (
    echo [ERROR] Model %MODEL% tidak ditemukan!
    pause
    exit /b 1
)

if not exist "%SYS_FILE%" (
    echo [ERROR] System prompt %SYS_FILE% tidak ditemukan!
    pause
    exit /b 1
)

echo Memuat Daiwa Scarlet 2B v3.1 (Pure CPU - 4 Threads)...
echo Ketik pesan lalu tekan Enter. Ketik /exit atau tekan Ctrl+C untuk keluar.
echo ========================================================================

powershell -NoProfile -Command "$sys = ((Get-Content -Raw -Encoding UTF8 -LiteralPath '\%SYS_FILE\%') -replace '\r?\n', ' ' -replace '\s+', ' ' -replace [char]34, [char]39).Trim(); & '\%ENGINE\%' -m '\%MODEL\%' -c 4096 -ngl 0 -t 4 -b 256 -ub 256 --temp 0.65 --top-p 0.95 --top-k 20 --min-p 0.0 --repeat-penalty 1.0 --reasoning-budget 0 -sys$sys"

pause