@echo off
REM ============================================================
REM  Comparte la plataforma con un LINK PUBLICO (gratis, sin cuenta)
REM  1) Inicia la plataforma en "modo publico" en una ventana
REM  2) Abre un tunel con localhost.run en esta ventana
REM  El link aparece abajo como https://XXXX.lhr.life
REM  Mientras esta ventana y la del servidor esten abiertas, el link funciona.
REM  Para cerrar: cierra ambas ventanas (o Ctrl+C).
REM ============================================================
cd /d "%~dp0"
start "Plataforma RX (servidor)" cmd /k "set PUBLICO=1&& set DASH_DEBUG=0&& venv\Scripts\python main.py"
echo Esperando a que la plataforma arranque (40 s)...
timeout /t 40 /nobreak >nul
echo.
echo Abriendo el tunel. Busca la linea que dice "tunneled with tls termination, https://...lhr.life"
echo.
ssh -o StrictHostKeyChecking=accept-new -o ServerAliveInterval=30 -R 80:127.0.0.1:8050 nokey@localhost.run
pause
