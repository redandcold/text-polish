@echo off
echo ================================
echo   초기 설정 실행 중...
echo ================================

echo.
echo [1/3] Python 패키지 설치 중...
cd backend
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ❌ Python 패키지 설치 실패!
    pause
    exit /b 1
)
cd ..
echo ✅ Python 패키지 설치 완료

echo.
echo [2/3] Node.js 패키지 설치 중...
cd frontend
call npm install
if %errorlevel% neq 0 (
    echo ❌ Node.js 패키지 설치 실패!
    pause
    exit /b 1
)
cd ..
echo ✅ Node.js 패키지 설치 완료

echo.
echo [3/3] 환경 파일 확인 중...
if not exist "backend\.env" (
    echo ❌ .env 파일이 없습니다!
    echo backend\.env 파일에 API 키를 설정해주세요.
    pause
    exit /b 1
)
echo ✅ 환경 파일 확인됨

echo.
echo ================================
echo    🎉 설정 완료!
echo ================================
echo 이제 start.bat을 실행하여 앱을 시작하세요.
pause