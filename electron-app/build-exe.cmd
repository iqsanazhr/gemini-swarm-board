@echo off
cd /d "%~dp0"
if not exist node_modules (
  echo Installing Electron dependencies...
  call npm install
)
echo Building portable Gemini-Swarm-Board.exe...
call npm run build:exe
echo Done! Check the dist\ folder.
