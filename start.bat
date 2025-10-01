@echo off
echo ================================
echo   RAG Essay Editor Starting...
echo ================================

echo.
echo [1/3] Starting Weaviate vector store...
docker-compose up -d
if %errorlevel% neq 0 (
    echo Error: Docker failed! Please check if Docker Desktop is running.
    pause
    exit /b 1
)

echo Success: Weaviate running at http://localhost:8080
timeout /t 5 /nobreak > nul

echo.
echo [2/3] Starting FastAPI backend...
start "FastAPI Backend" cmd /k "text_polish\Scripts\activate && cd backend && python -m uvicorn app.main:app --reload"

echo Success: Backend starting at http://localhost:8000
timeout /t 3 /nobreak > nul

echo.
echo [3/3] Starting Next.js frontend...
start "Next.js Frontend" cmd /k "cd frontend && npm run dev"

echo Success: Frontend starting at http://localhost:3000

echo.
echo ================================
echo    All services are running!
echo ================================
echo Frontend: http://localhost:3000
echo Backend API: http://localhost:8000/docs
echo Weaviate: http://localhost:8080
echo.
echo Press any key to close this window...
pause