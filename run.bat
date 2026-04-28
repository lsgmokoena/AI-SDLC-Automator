@echo off
REM AI SDLC Automator - One-Command Startup (Batch Version)
REM Usage: run.bat

echo Starting AI SDLC Automator...
powershell.exe -ExecutionPolicy Bypass -File "%~dp0start-services.ps1"
