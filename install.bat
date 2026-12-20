@echo off
title Install Dependencies

echo ========================================
echo Installing Little Monster Dependencies
echo ========================================
echo.

:: Check pip
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] pip not found!
    echo Please ensure Python is installed correctly
    pause
    exit /b 1
)

echo [1/3] Installing pdfplumber...
pip install pdfplumber

echo [2/3] Installing translators...
pip install translators

echo [3/3] Installing python-docx...
pip install python-docx

echo.
echo ========================================
echo Installation Complete!
echo You can now run "启动工具.bat" to start the program
echo ========================================
pause
