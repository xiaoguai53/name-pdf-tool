@echo off
title Install Dependencies

echo ========================================
echo Installing Little Monster Dependencies
echo ========================================
echo.

pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] pip not found!
    echo Please ensure Python is installed correctly
    pause
    exit /b 1
)

echo Installing pdfplumber...
pip install pdfplumber

echo.
echo ========================================
echo Installation Complete!
echo You can now run "启动工具.bat" to start the program
echo ========================================
pause
