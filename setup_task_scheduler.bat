@echo off
chcp 65001 > nul
setlocal

cd /d "%~dp0"

set TASK_NAME=WeeklyEnglishScriptUpdater
set SCRIPT_PATH=%~dp0run_weekly_updater.bat

echo ======================================================================
echo [Windows 작업 스케줄러 등록] 주간 유튜브 영어 스크립트 자동 생성기
echo ======================================================================
echo.
echo 등록 작업명 : %TASK_NAME%
echo 실행 대상   : %SCRIPT_PATH%
echo 실행 주기   : 매주 일요일 오후 8시 (20:00)
echo 스마트 기능 : [ON] 예약 시간 놓쳤을 때 (PC 꺼져있었을 때) 다음 켤 때 자동 실행
echo.

:: PowerShell을 사용하여 '놓친 시작 후 즉시 실행(StartWhenAvailable)' 옵션 포함 등록
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$action = New-ScheduledTaskAction -Execute '%SCRIPT_PATH%' -WorkingDirectory '%~dp0';" ^
    "$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 20:00;" ^
    "$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 2);" ^
    "$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Highest;" ^
    "Register-ScheduledTask -TaskName '%TASK_NAME%' -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null;"

if %ERRORLEVEL% equ 0 (
    echo.
    echo ======================================================================
    echo [성공] 윈도우 작업 스케줄러에 완벽하게 등록되었습니다!
    echo.
    echo • 매주 일요일 저녁 8시에 자동으로 5개 채널의 새 영상을 수집합니다.
    echo • 일요일 저녁에 PC가 꺼져 있더라도, 월요일에 PC를 켜면 자동으로
    echo   밀린 작업을 감지하여 스크립트 문서를 만들어줍니다.
    echo ======================================================================
) else (
    echo.
    echo ======================================================================
    echo [안내] 관리자 권한이 필요할 수 있습니다.
    echo 이 배치 파일을 마우스 우클릭 후 '관리자 권한으로 실행'을 선택해주세요.
    echo ======================================================================
)

pause
