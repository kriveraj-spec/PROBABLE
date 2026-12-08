@echo off
REM Rutina diaria de PROBABLE (aprobada por Rivera el 8 dic 2026). Audita el registro, sigue el cambio
REM de mes en simulacion (solo lee datos de Alpaca) y actualiza el panel. No opera. Repetirla no duplica nada.
REM Programar (una vez, en PowerShell):
REM   schtasks /Create /TN PROBABLE_rutina /SC WEEKLY /D MON,TUE,WED,THU,FRI /ST 17:30 /TR "C:\dev\PROBABLE\herramientas\rutina_diaria.cmd"
cd /d C:\dev\PROBABLE
set PYTHONIOENCODING=utf-8
echo ==== %DATE% %TIME% >> salidas\rutina.log
"C:\Users\kaleb\.local\bin\uv.exe" run --locked python -m herramientas.rutina --tom >> salidas\rutina.log 2>&1
