@echo off
REM Job Application Bot - Windows UTF-8 Launcher
REM This fixes Unicode/Emoji display issues

echo ========================================
echo Job Application Automation Bot
echo ========================================
echo.

REM Set UTF-8 encoding for console
chcp 65001 >nul

REM Set environment variable for Python UTF-8
set PYTHONIOENCODING=utf-8

echo Starting bot with UTF-8 encoding...
echo.

REM Run the bot
python run.py

REM Pause at the end to see any errors
pause
