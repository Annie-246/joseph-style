@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Dang mo app plan dung Joseph Style... (dong cua so nay = tat app)
python -X utf8 "%USERPROFILE%\.claude\skills\joseph-style\app\server.py" "%~dp0."
pause
