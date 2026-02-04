@echo off
REM 광고 대시보드 실행 스크립트
REM Windows 사용자를 위한 간편 실행 파일

echo ========================================
echo     광고 대시보드 실행
echo ========================================
echo.

REM 현재 디렉토리를 스크립트 위치로 변경
cd /d %~dp0

echo [1/2] Python 버전 확인 중...
python --version
if %errorlevel% neq 0 (
    echo.
    echo 오류: Python이 설치되지 않았거나 PATH에 없습니다.
    echo Python을 설치하고 다시 시도하세요.
    pause
    exit /b 1
)

echo.
echo [2/2] Streamlit 대시보드 실행 중...
echo.
echo 브라우저가 자동으로 열립니다.
echo 종료하려면 이 창에서 Ctrl+C를 누르세요.
echo.
echo ========================================
echo.

streamlit run dashboard.py

pause
