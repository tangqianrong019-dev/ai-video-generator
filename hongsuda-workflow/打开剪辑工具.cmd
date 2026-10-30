@echo off
chcp 65001 >nul
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\openfilm.ps1" open "%~dp0examples\openfilm\小新解说_意大利EUB_V3_卡通男声"
pause
