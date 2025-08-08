@echo off
echo ========================================
echo    Iniciando n8n con Docker
echo ========================================
echo.
echo Credenciales de acceso:
echo Usuario: admin
echo Contraseña: marketplace123
echo URL: http://localhost:5678
echo.
echo Presiona Ctrl+C para detener n8n
echo ========================================
echo.

docker-compose up n8n
