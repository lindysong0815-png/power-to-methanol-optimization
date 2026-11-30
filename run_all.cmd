@echo off
cd /d "%~dp0"
python models\heat_integration.py
if errorlevel 1 exit /b 1
python models\flexible_operation.py
if errorlevel 1 exit /b 1
python models\compare_scenarios.py
if errorlevel 1 exit /b 1
python models\sensitivity_analysis.py
if errorlevel 1 exit /b 1
echo Completed. See results folder.
