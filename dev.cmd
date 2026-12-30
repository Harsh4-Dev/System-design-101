@echo off
rem Opens the finished world, with everything built and nothing hidden, to look around and to test. Your own game is not touched.
rem Opens it from a small local server. WebAssembly does not run from a file opened by double click.
cd /d "%~dp0"
where node >nul 2>nul
if not errorlevel 1 (start "" "http://127.0.0.1:5173/?dev" & node serve.mjs 5173 & exit /b)
where python >nul 2>nul
if not errorlevel 1 (start "" "http://127.0.0.1:5173/?dev" & python -m http.server 5173 --bind 127.0.0.1 -d dist & exit /b)
echo Install Node.js or Python to play from this folder, or put the dist folder on any web host.
pause
