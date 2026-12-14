@echo off
rem Colonization Casual: Git-Ordner <-> Spielpaket tauschen (Entwickler-Rechner).
rem Ohne Angabe wird umgeschaltet. Sonst: -Mode Partie, -Mode Entwicklung, -Mode Status, -Version 0.8.1
copy /y "%~dp0Casual-Tausch.ps1" "%TEMP%\Casual-Tausch.ps1" >nul
start "Colonization Casual Tausch" /D "%TEMP%" powershell -NoProfile -ExecutionPolicy Bypass -File "%TEMP%\Casual-Tausch.ps1" -ModsDir "%~dp0..\..\.." %*
exit
