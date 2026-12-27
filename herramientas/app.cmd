@echo off
REM Abre la app de PROBABLE en el navegador (doble clic). Solo lee datos: no manda ordenes. Para cerrarla, cierra esta ventana.
cd /d "%~dp0.."
set PYTHONIOENCODING=utf-8
uv run --locked python -m herramientas.app
if errorlevel 1 pause
