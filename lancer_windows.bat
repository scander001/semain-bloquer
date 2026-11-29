@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python 3 est introuvable. Installez Python 3 depuis python.org, puis relancez ce fichier.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv
if errorlevel 1 goto erreur
.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto erreur
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto erreur
.venv\Scripts\python.exe lancer_local.py
pause
exit /b 0
:erreur
echo Une erreur est survenue pendant l'installation. Vérifiez Python et votre connexion Internet.
pause
exit /b 1
