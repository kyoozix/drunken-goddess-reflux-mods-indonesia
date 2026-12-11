@echo off
rem Peluncur installer. Pasang: install_mod.bat   Copot: install_mod.bat --uninstall   Folder game manual: install_mod.bat --game "D:\...\PUKEY_GODDESS_SHOT_TRICK"
where py >nul 2>nul
if errorlevel 1 (python "%~dp0scripts\install_mod.py" %*) else (py -3 "%~dp0scripts\install_mod.py" %*)
pause
