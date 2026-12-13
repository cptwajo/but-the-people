@echo off
rem Colonization Casual: holt die neueste feste Version von GitHub.
rem Optional eine bestimmte Version: Casual-Update.bat -Version 0.8
copy /y "%~dp0Casual-Update.ps1" "%TEMP%\Casual-Update.ps1" >nul
start "Colonization Casual Update" /D "%TEMP%" powershell -NoProfile -ExecutionPolicy Bypass -File "%TEMP%\Casual-Update.ps1" -ModDir "%~dp0." %*
exit
