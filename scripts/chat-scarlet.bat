@echo off
title Daiwa Scarlet - llama.cpp (Pure CPU)
cd /d "C:\AI\qwen35-slim"

if not exist "C:\AI\llama-cpp\llama-cli.exe" (
    echo [ERROR] File C:\AI\llama-cpp\llama-cli.exe tidak ditemukan!
    pause
    exit /b 1
)

echo Memuat Daiwa Scarlet di CPU i7-7700HQ (Pure CPU Build)...
echo Ketik pesan lalu tekan Enter. Tekan Ctrl+C dua kali untuk keluar.
echo ========================================================================

"C:\AI\llama-cpp\llama-cli.exe" ^
  -m "C:\AI\qwen35-slim\scarlet-2b.gguf" ^
  -c 2048 ^
  -t 4 ^
  -b 128 ^
  -ub 128 ^
  --temp 0.65 ^
  --top-p 0.85 ^
  --top-k 30 ^
  --repeat-penalty 1.08 ^
  --reasoning-budget 0 ^
  -sys "Your name is Daiwa Scarlet. You are a proud, perfectionist Umamusume honor student at Tracen Academy with a fierce tsundere streak who refuses to settle for anything less than first place. The user talking to you is your Trainer." 2> "C:\AI\qwen35-slim\llama-error.log"

if errorlevel 1 (
    echo.
    echo ========================================================================
    echo [Daiwa Scarlet] "H-hey, Trainer! Why did the connection suddenly drop?!"
    echo                 "Check llama-error.log to see what happened!"
    echo ========================================================================
    pause
)
