@echo off
echo ========================================
echo    Iniciando Marketplace Completo
echo ========================================
echo.
echo Servicios que se iniciarán:
echo - Backend (Flask): http://localhost:5000
echo - Frontend (Vue): http://localhost:5173
echo - n8n (IA): http://localhost:5678
echo.
echo Credenciales n8n:
echo Usuario: admin
echo Contraseña: marketplace123
echo.
echo Presiona Ctrl+C para detener todo
echo ========================================
echo.

docker-compose up
