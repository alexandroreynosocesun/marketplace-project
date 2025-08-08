@echo off
echo ========================================
echo    Deteniendo n8n
echo ========================================
echo.

docker-compose down n8n

echo.
echo n8n ha sido detenido correctamente
echo ========================================
pause
