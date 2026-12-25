@echo off
setlocal
chcp 65001 >nul
title The Komal 5Stars Restaurant and POS System (CLI Edition)
color 0F
cd /d "%~dp0"

cls
echo.
echo ========================================================================
echo       THE KOMAL 5STARS FINE DINING RESTAURANT AND POS SYSTEM (CLI)
echo ========================================================================
echo   Project   : Project 1 - Restaurant Management System (Console POS)
echo   Developer : Komal
echo   Location  : %~dp0
echo ========================================================================
echo.

:: 1. Check if Python is installed in PATH
where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    where py >nul 2>&1
    if %ERRORLEVEL% NEQ 0 (
        color 0C
        echo [ERROR] Python is not installed or not in your system PATH!
        echo.
        echo Please follow these steps:
        echo   1. Download Python from https://www.python.org/downloads/
        echo   2. During installation, check the box: "Add python.exe to PATH"
        echo   3. Restart this launcher.
        echo.
        pause
        exit /b 1
    ) else (
        set "PY_CMD=py"
    )
) else (
    set "PY_CMD=python"
)

:: 2. Launch the Application
echo Starting Restaurant POS System...
echo ------------------------------------------------------------------------
echo.
%PY_CMD% main.py

:: 3. Graceful termination
echo.
echo ========================================================================
echo   Session finished. Thank you for using The Komal 5Stars POS System!
echo ========================================================================
echo.
pause
