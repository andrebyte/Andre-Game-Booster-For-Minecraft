@echo off
setlocal enabledelayedexpansion
title AndreBooster - Gaming Mode Launcher
color 0b
cls

echo ============================================================
echo           ANDREBOOSTER - MINECRAFT OPTIMIZER
echo ============================================================
echo.

:: Yönetici kontrolü
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Yonetici yetkisi gerekiyor. Lutfen gelen uyariya 'Evet' deyin.
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

:: Dosyanın olduğu klasöre geçiş
cd /d "%~dp0"

:: Python kontrolü
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [x] HATA: Python sisteme yuklu degil veya PATH'e ekli degil.
    echo Lutfen Python'u yukleyip tekrar deneyin.
    pause
    exit /b
)

:: psutil kontrolü ve kurulumu
python -c "import psutil" >nul 2>&1
if %errorlevel% neq 0 (
    echo [+] 'psutil' bileseni eksik, yukleniyor...
    python -m pip install psutil
    if %errorlevel% neq 0 (
        echo [x] HATA: 'psutil' yuklenemedi. Internet baglantinizi kontrol edin.
        pause
        exit /b
    )
)

echo [+] Hazirliklar tamamlandi. Script baslatiliyor...
echo.

:: Python scriptini çalıştır ve hata olursa pencereyi açık tut
python andre_booster.py
if %errorlevel% neq 0 (
    echo.
    echo [x] Script calisirken bir hata olustu. Yukaridaki hatayi kontrol edin.
)

echo.
echo ============================================================
echo   [+] Islem tamamlandi. Cikmak icin bir tusa basin.
echo ============================================================
pause
