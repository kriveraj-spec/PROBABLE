@echo off
REM Corto plazo en la cuenta paper de Alpaca (autorizado por Rivera el 10 dic 2026). Revisa cada 2 minutos
REM de 9:20 a 16:00 de Nueva York; abre y cierra el mismo dia. Para detenerlo: crear salidas\PARAR_PAPER.
REM Programar (una vez, en PowerShell):
REM   schtasks /Create /TN PROBABLE_intradia /SC WEEKLY /D MON,TUE,WED,THU,FRI /ST 09:20 /TR "C:\dev\PROBABLE\herramientas\intradia_paper.cmd"
cd /d C:\dev\PROBABLE
set PYTHONIOENCODING=utf-8
echo ==== %DATE% %TIME% >> salidas\paper_intradia.log
"C:\Users\kaleb\.local\bin\uv.exe" run --locked python -m herramientas.paper_intradia --bucle --enviar >> salidas\paper_intradia.log 2>&1
