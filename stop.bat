@echo off
echo ================================
echo   모든 서비스 종료 중...
echo ================================

echo.
echo [1/3] Docker 컨테이너 종료 중...
docker-compose down
echo ✅ Weaviate 종료됨

echo.
echo [2/3] Python 프로세스 종료 중...
taskkill /f /im python.exe 2>nul
echo ✅ FastAPI 종료됨

echo.
echo [3/3] Node.js 프로세스 종료 중...
taskkill /f /im node.exe 2>nul
echo ✅ Next.js 종료됨

echo.
echo ================================
echo    🛑 모든 서비스가 종료됨!
echo ================================
pause