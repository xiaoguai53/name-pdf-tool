@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
title Little Monster PDF Tool v5.0

cls
echo ========================================
echo   Little Monster PDF Tool v5.0
echo ========================================
echo.

:: Check Python
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found!
    echo Please install Python 3.7 or higher
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] Checking Python...
python --version
echo.

:: Check dependencies
echo [2/3] Checking dependencies...
python -c "import pdfplumber, translators, docx" >nul 2>&1
if %errorlevel% neq 0 (
    echo Dependencies not found. Installing...
    echo.
    pip install --quiet pdfplumber translators python-docx
    if %errorlevel% neq 0 (
        echo.
        echo [ERROR] Failed to install dependencies!
        echo Please try these commands manually:
        echo   pip install --upgrade pip
        echo   pip install pdfplumber translators python-docx
        echo.
        pause
        exit /b 1
    )
    echo Dependencies installed successfully.
) else (
    echo All dependencies are installed.
)
echo.

:: Start program
echo [3/3] Starting program...
echo.
python main.py

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Program encountered an error!
    echo.
    pause
)
