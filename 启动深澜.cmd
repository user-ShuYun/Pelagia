@echo off
cd /d "%~dp0"
if exist "Windows\Pelagia.exe" (
  start "" "%~dp0Windows\Pelagia.exe"
) else (
  start "" "%~dp0..\tools\Godot_v4.5.1-stable_win64.exe" --path "%~dp0game"
)

