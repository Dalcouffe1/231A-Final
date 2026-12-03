@echo off
rem Double-click to open the Advanced Controls study workspace.
rem The server runs in a minimized window; close that window to stop it.
powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%~dp0start.ps1" -Open
