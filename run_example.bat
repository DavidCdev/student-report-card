@echo off
echo Running Student Mark Manager with sample data...
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Python not found! Please install Python 3.8 or higher.
    pause
    exit /b 1
)

REM Run with sample data
python student_mark_manager.py --students sample_students.json --output output

echo.
echo Check the 'output' folder for generated reports!
echo.
pause

